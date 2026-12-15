#!/usr/bin/env python3
"""Import Neruina auto-reports (ticking errors) into data/neruina-reports.csv.

Neruina (https://github.com/Bawnorton/Neruina, MIT) suspends an entity, block entity,
block state or item stack that throws while ticking, instead of crashing the world.
Its in-game "Report" button opens an issue in Bawnorton/NeruinaAutoReports with a
Minecraft crash report of the error. This script reads those issues through the public
GitHub API and keeps one row per distinct stack trace:

  * the mod ids Neruina suspected (from the issue title),
  * what ticked (entity, block_entity, ...) and its registry id,
  * the exception class and the first stack frame outside Minecraft, Java and the loaders,
  * Minecraft versions, loaders and suspected-mod versions seen,
  * how many reports share the trace, first/last report date, issue numbers and a link.

NeruinaAutoReports declares no license, so no crash-report text is copied: only the
facts above and the link to the issue. Exception messages, positions, entity names and
full mod lists are not stored either (they can hold player or world details).

Reports cover ticking errors only, not startup crashes, mixin failures or OOMs.

    python scripts/neruina_import.py                 # incremental: new issues only
    python scripts/neruina_import.py --full          # re-read every issue
    python scripts/neruina_import.py --from-json f   # offline, a JSON list of issues (tests)

Set GITHUB_TOKEN (or GH_TOKEN) to raise the API limit from 60 to 5,000 calls an hour.
The token is only read from the environment and only sent to api.github.com.
"""
import argparse, csv, hashlib, json, os, pathlib, re, sys, time, urllib.error, urllib.request

REPO = "Bawnorton/NeruinaAutoReports"
API = "https://api.github.com"
ISSUE_URL = f"https://github.com/{REPO}/issues/"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "neruina-reports.csv"
SKIPPED = ROOT / "data" / "neruina-reports-skipped.csv"

COLUMNS = ["trace_id", "mod_ids", "cause_type", "cause_id", "exception", "top_frame", "mc_versions",
           "loaders", "mod_versions", "reports", "first_seen", "last_seen", "issues", "source"]
SKIP_COLUMNS = ["issue", "reason", "date"]
# Reasons that will not change on a later run. Others (a gist that failed to load) are retried.
PERMANENT = {"no_report", "no_stack_trace"}

CAUSE_TYPES = {"entity": "entity", "blockentity": "block_entity", "block entity": "block_entity",
               "blockstate": "block_state", "block state": "block_state", "itemstack": "item_stack",
               "item stack": "item_stack", "unknown": "unknown"}
# Frames from these packages say nothing about which mod broke.
NOISE = ("java.", "javax.", "jdk.", "sun.", "com.sun.", "net.minecraft.", "com.mojang.",
         "net.minecraftforge.", "net.neoforged.", "net.fabricmc.", "org.quiltmc.", "cpw.mods.",
         "org.spongepowered.", "com.bawnorton.neruina.", "it.unimi.", "com.google.", "org.apache.",
         "io.netty.", "org.slf4j.", "MC-BOOTSTRAP")
FRAMES_IN_HASH = 15

RID = r"[a-z0-9_.-]+:[a-z0-9_./-]+"
RE_DESC = re.compile(r"^Description: Ticking (.+?)\s*$", re.M)
RE_EXC = re.compile(r"^\s*((?:[A-Za-z_$][\w$]*\.)+[A-Za-z_$][\w$]*)(?::\s.*)?$")
RE_FRAME = re.compile(r"^\s*at\s+(?:\S*/)?([\w$.<>-]+)\.([\w$<>-]+)\(")
RE_GIST = re.compile(r"https://gist\.github\.com/(?:([\w-]+)/)?([0-9a-f]{20,40})")
RE_CODE = re.compile(r"```[^\n]*\n(.*?)```", re.S)


def _get(url, token):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "DatabaseMC-neruina-import",
               "X-GitHub-Api-Version": "2022-11-28"}
    if token and url.startswith(API):
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) and attempt < 2 and e.headers.get("Retry-After"):
                time.sleep(min(int(e.headers["Retry-After"]), 60))
                continue
            print(f"GitHub answered {e.code} for {url}: {e.read()[:300].decode('utf-8', 'replace')}")
            raise


def fetch_issues(token):
    """Every issue of the repo, oldest first (pull requests left out).

    The Actions GITHUB_TOKEN is scoped to this repo and can get an empty list for
    another repo's issues. The repo is public, so on an empty or refused first page
    the listing goes on without the token (60 calls an hour is plenty for ~10 pages).
    """
    page = 1
    while True:
        url = f"{API}/repos/{REPO}/issues?state=all&sort=created&direction=asc&per_page=100&page={page}"
        try:
            batch = _get(url, token)
        except urllib.error.HTTPError as e:
            if page != 1 or not token or e.code not in (401, 403, 404):
                raise
            batch = None
        if page == 1 and token and not batch:
            print("listing with the token gave nothing; listing without it")
            token = None
            batch = _get(url, None)
        if not batch:
            return
        for it in batch:
            if "pull_request" not in it:
                yield it
        if len(batch) < 100:  # last page; asking past it can get a 422
            return
        page += 1


def fetch_gist(owner, gist_id, token):
    """Crash report text of a gist. The raw address needs no API call, so it does not
    use up the API limit; the API is only asked when the link has no owner."""
    if owner:
        with urllib.request.urlopen(urllib.request.Request(
                f"https://gist.githubusercontent.com/{owner}/{gist_id}/raw",
                headers={"User-Agent": "DatabaseMC-neruina-import"}), timeout=60) as r:
            return r.read().decode("utf-8", "replace")
    g = _get(f"{API}/gists/{gist_id}", token)
    for f in g.get("files", {}).values():
        if f.get("truncated") and f.get("raw_url", "").startswith("https://gist.githubusercontent.com/"):
            with urllib.request.urlopen(f["raw_url"], timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        if f.get("content"):
            return f["content"]
    return None


def norm_frame(cls, method):
    cls = re.sub(r"\$\$Lambda.*", "$$Lambda", cls)
    method = re.sub(r"handler\$[0-9a-z]{3}\d{3}\$", "handler$", method)
    method = re.sub(r"lambda\$(\w+?)\$\d+$", r"lambda$\1", method)
    return f"{cls}.{method}"


def is_mod_frame(frame):
    return not frame.startswith(NOISE) or "handler$" in frame.rsplit(".", 1)[-1]


def parse_report(text):
    """Facts from one crash report, or None when it has no stack trace."""
    m = RE_DESC.search(text)
    if not m:
        return None
    cause_type = CAUSE_TYPES.get(m.group(1).strip().lower(), "unknown")
    exception, frames = None, []
    for line in text[m.end():].splitlines():
        if exception is None:
            e = RE_EXC.match(line)
            if e and not line.lstrip().startswith("at "):
                exception = e.group(1)
            continue
        f = RE_FRAME.match(line)
        if f:
            frames.append(norm_frame(f.group(1), f.group(2)))
        elif frames:
            break
    if not exception or not frames:
        return None

    id_pattern = {"entity": rf"Entity Type: ({RID})", "block_entity": rf"\bName: ({RID}) //",
                  "block_state": rf"BlockState: Block\{{({RID})\}}",
                  "item_stack": rf"ItemStack: \d+ ({RID})"}.get(cause_type)
    c = re.search(id_pattern, text) if id_pattern else None
    cause_id = c.group(1) if c else None

    mc = re.search(r"Minecraft Version: (\d[\w.\-]*)", text)
    if re.search(r"NeoForge: net\.neoforged:", text):
        loader = "neoforge"
    elif re.search(r"Forge: net\.minecraftforge:", text):
        loader = "forge"
    elif re.search(r"Quilt Mods:|quilt_loader", text):
        loader = "quilt"
    elif re.search(r"Fabric Mods:|fabricloader", text):
        loader = "fabric"
    else:
        loader = None

    versions = {}
    # Forge/NeoForge mod list: file.jar |Name |modid |version |STATE |...
    for mid, ver in re.findall(r"^[ \t]*[^|\n]+\|[^|\n]*\|\s*([a-z0-9_.-]+)\s*\|\s*(\S+)\s*\|", text, re.M):
        versions.setdefault(mid, ver)
    # Fabric/Quilt mod list: "\t\tmodid: Mod Name 1.2.3"
    for mid, ver in re.findall(r"^\t\t([a-z0-9_.-]+): .* (\S+)$", text, re.M):
        versions.setdefault(mid, ver)

    top = next((f for f in frames if is_mod_frame(f)), frames[0])
    key = "\n".join([exception] + frames[:FRAMES_IN_HASH])
    return {
        "trace_id": hashlib.sha1(key.encode()).hexdigest()[:12],
        "cause_type": cause_type, "cause_id": cause_id or "", "exception": exception, "top_frame": top,
        "mc_version": mc.group(1) if mc else None, "loader": loader, "versions": versions,
    }


def suspects(title, body):
    ids = []
    t = re.search(r"\[([^\]]*)\]", title or "")
    if t:
        ids += [s.strip() for s in t.group(1).split(",")]
    d = re.search(r'ticking exception in "([^"]+)"', body or "")
    if d:
        ids.append(d.group(1))
    ids += re.findall(r"^- \[([a-z0-9_.-]+)\]\(", body or "", re.M)
    ids += re.findall(r"^- ([a-z0-9_.-]+): Not opted", body or "", re.M)
    return sorted({i for i in ids if re.fullmatch(r"[a-z0-9_.-]+", i) and i not in ("unknown", "*")})


def parse_issue(issue, gist_reader):
    """(facts, None) or (None, reason)."""
    body = issue.get("body") or ""
    text = None
    for block in RE_CODE.findall(body):
        if "Description:" in block:
            text = block
            break
    if text is None:
        g = RE_GIST.search(body)
        if g:
            try:
                text = gist_reader(g.group(1), g.group(2))
            except Exception:  # network or API error: retry on a later run
                return None, "gist_failed"
            if text is None:
                return None, "gist_failed"
        elif "Description:" in body:
            text = body
    if text is None:
        return None, "no_report"
    facts = parse_report(text)
    if facts is None:
        return None, "no_stack_trace"
    facts["mod_ids"] = suspects(issue.get("title"), body)
    facts["number"] = int(issue["number"])
    facts["date"] = (issue.get("created_at") or "")[:10]
    return facts, None


def split(v):
    return [x for x in v.split(";") if x] if v else []


def merge(rows, f):
    r = rows.get(f["trace_id"])
    if r is None:
        r = rows[f["trace_id"]] = {c: "" for c in COLUMNS}
        r.update(trace_id=f["trace_id"], cause_type=f["cause_type"], cause_id=f["cause_id"],
                 exception=f["exception"], top_frame=f["top_frame"])
    issues = {int(x) for x in split(r["issues"])}
    if f["number"] in issues:
        return
    issues.add(f["number"])
    r["issues"] = ";".join(str(x) for x in sorted(issues))
    r["source"] = ISSUE_URL + str(min(issues))
    r["reports"] = str(len(issues))
    r["mod_ids"] = ";".join(sorted(set(split(r["mod_ids"])) | set(f["mod_ids"])))
    if f["mc_version"]:
        r["mc_versions"] = ";".join(sorted(set(split(r["mc_versions"])) | {f["mc_version"]}))
    if f["loader"]:
        r["loaders"] = ";".join(sorted(set(split(r["loaders"])) | {f["loader"]}))
    mv = {f"{m}@{f['versions'][m]}" for m in f["mod_ids"] if m in f["versions"]}
    r["mod_versions"] = ";".join(sorted(set(split(r["mod_versions"])) | mv))
    if not r["cause_id"] and f["cause_id"]:
        r["cause_id"] = f["cause_id"]
    if f["date"]:
        r["first_seen"] = min(filter(None, [r["first_seen"], f["date"]]))
        r["last_seen"] = max(filter(None, [r["last_seen"], f["date"]]))


def read_csv(path, key):
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as fh:
        return {r[key]: r for r in csv.DictReader(fh)}


def write_csv(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, columns, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--full", action="store_true", help="re-read every issue, not only new ones")
    ap.add_argument("--from-json", help="offline: read issues from this JSON list instead of the API")
    ap.add_argument("--out", default=str(OUT), help="CSV to update (default data/neruina-reports.csv)")
    ap.add_argument("--skipped", default=str(SKIPPED), help="CSV of issues that gave no row")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out, skipped_path = pathlib.Path(a.out), pathlib.Path(a.skipped)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    rows = {} if a.full else read_csv(out, "trace_id")
    skipped = {} if a.full else read_csv(skipped_path, "issue")
    done = {int(n) for r in rows.values() for n in split(r["issues"])}
    done |= {int(k) for k, s in skipped.items() if s["reason"] in PERMANENT}

    if a.from_json:
        issues = json.loads(pathlib.Path(a.from_json).read_text(encoding="utf-8"))
        gists = {}
        for it in issues:
            gists.update(it.pop("_gists", {}))
        gist_reader = lambda owner, gid: gists.get(gid)
    else:
        issues = fetch_issues(token)
        gist_reader = lambda owner, gid: fetch_gist(owner, gid, token)

    added = new_skips = seen = 0
    for it in issues:
        seen += 1
        n = int(it["number"])
        if n in done:
            continue
        facts, reason = parse_issue(it, gist_reader)
        if facts:
            merge(rows, facts)
            skipped.pop(str(n), None)
            added += 1
        else:
            skipped[str(n)] = {"issue": str(n), "reason": reason, "date": (it.get("created_at") or "")[:10]}
            new_skips += 1

    if a.full and not seen:
        sys.exit("no issues were read: nothing written (check the API answer above)")

    ordered = sorted(rows.values(), key=lambda r: (r["first_seen"], r["trace_id"]))
    write_csv(out, COLUMNS, ordered)
    write_csv(skipped_path, SKIP_COLUMNS, sorted(skipped.values(), key=lambda s: int(s["issue"])))
    print(f"{seen} issues read, {added} reports imported, {new_skips} skipped; "
          f"{len(rows)} distinct traces in {out.name}")


if __name__ == "__main__":
    main()
