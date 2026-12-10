#!/usr/bin/env python3
"""Look up a mods folder on Modrinth by file hash.

Reports (a) pairs present in the folder that an author declared incompatible and
(b) the per-version `environment` label, to cross-check sides. Read only: only
SHA-1 hashes and Modrinth ids are sent. Labels are written by mod authors and can
be wrong or missing, so an empty result does not prove compatibility.

    python modrinth_check.py <modsDir> [--json out.json]
"""
import argparse, hashlib, json, pathlib, sys, urllib.parse, urllib.request

API = "https://api.modrinth.com/v2"
UA = {"User-Agent": "modpack-tools/1.0 (personal use)"}


def call(path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = dict(UA, **({"Content-Type": "application/json"} if data else {}))
    with urllib.request.urlopen(urllib.request.Request(API + path, data=data, headers=headers), timeout=60) as r:
        return json.load(r)


def chunks(seq, n=100):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mods_dir")
    ap.add_argument("--json", help="also write the raw result to this file")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    jars = sorted(p for p in pathlib.Path(a.mods_dir).iterdir() if p.suffix == ".jar" and p.is_file())
    if not jars:
        sys.exit(f"no .jar files in {a.mods_dir}")
    by_hash = {hashlib.sha1(p.read_bytes()).hexdigest(): p.name for p in jars}

    versions = {}
    for part in chunks(list(by_hash)):
        versions.update(call("/version_files", {"hashes": part, "algorithm": "sha1"}))

    present = {v["project_id"]: by_hash[h] for h, v in versions.items()}
    by_version_id = {v["id"]: by_hash[h] for h, v in versions.items()}

    pairs = []
    for h, v in versions.items():
        for d in v.get("dependencies", []):
            if d.get("dependency_type") != "incompatible":
                continue
            # A dependency that names a version is incompatible with that version only.
            other = by_version_id.get(d["version_id"]) if d.get("version_id") else present.get(d.get("project_id"))
            if other and other != by_hash[h]:
                pairs.append((by_hash[h], other))

    env = {by_hash[h]: v.get("environment") or "unknown" for h, v in versions.items()}
    unknown = sorted(n for h, n in by_hash.items() if h not in versions)

    print(f"{len(jars)} jars: {len(versions)} found on Modrinth, {len(unknown)} not found")
    print(f"\n--- declared incompatible, both present: {len(pairs)} ---")
    for x, y in sorted(pairs):
        print(f"{x}  declares  {y}")
    print("\n--- environment per version ---")
    groups = {}
    for name, e in env.items():
        groups.setdefault(e, []).append(name)
    for e, names in sorted(groups.items()):
        print(f"{e}: {len(names)}")
    for e in ("client_only", "server_only", "singleplayer_only", "dedicated_server_only"):
        if e in groups:
            print(f"\n[{e}] " + "; ".join(sorted(groups[e])))
    if a.json:
        pathlib.Path(a.json).write_text(
            json.dumps({"incompatible": pairs, "environment": env, "not_found": unknown}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
