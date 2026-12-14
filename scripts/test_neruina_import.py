#!/usr/bin/env python3
"""Offline test of neruina_import.py on synthetic issues in tests/fixtures/neruina/issues.json.

Checks dedup (two reports of one trace with other line numbers give one row), the gist path,
skipped issues and that a second run changes nothing.
    python scripts/test_neruina_import.py
"""
import csv, pathlib, subprocess, sys, tempfile

root = pathlib.Path(__file__).resolve().parent.parent
fixture = root / "tests" / "fixtures" / "neruina" / "issues.json"
script = root / "scripts" / "neruina_import.py"


def run(out, skipped):
    subprocess.run([sys.executable, "-I", str(script), "--from-json", str(fixture),
                    "--out", str(out), "--skipped", str(skipped)], check=True, capture_output=True)
    with out.open(encoding="utf-8", newline="") as a, skipped.open(encoding="utf-8", newline="") as b:
        return list(csv.DictReader(a)), list(csv.DictReader(b)), out.read_bytes() + skipped.read_bytes()


with tempfile.TemporaryDirectory() as d:
    out, skipped = pathlib.Path(d, "r.csv"), pathlib.Path(d, "s.csv")
    rows, skips, first = run(out, skipped)
    _, _, second = run(out, skipped)

bad = []
by_mod = {r["mod_ids"]: r for r in rows}
expect = {
    "examplemobs;otherlib": dict(cause_type="entity", cause_id="examplemobs:ghoul", reports="2", issues="10;11",
                                 exception="java.lang.NullPointerException", loaders="forge", mc_versions="1.20.1",
                                 top_frame="com.example.mobs.entity.Ghoul.aiStep", mod_versions="examplemobs@2.1.0",
                                 first_seen="2026-11-02", last_seen="2026-11-03"),
    "examplepipes": dict(cause_type="block_entity", cause_id="examplepipes:pipe", reports="1", issues="12",
                         loaders="fabric", mc_versions="1.21.1", mod_versions="examplepipes@1.4.0",
                         top_frame="net.minecraft.class_2586.handler$examplepipes$onTick"),
}
if len(rows) != 2:
    bad.append(f"expected 2 rows, got {len(rows)}")
for mods, want in expect.items():
    r = by_mod.get(mods)
    if r is None:
        bad.append(f"no row for {mods}")
        continue
    bad += [f"{mods}.{k}: {r[k]!r} != {v!r}" for k, v in want.items() if r[k] != v]
if {(s["issue"], s["reason"]) for s in skips} != {("13", "no_report"), ("14", "gist_failed")}:
    bad.append(f"skipped: {skips}")
if first != second:
    bad.append("second run changed the output")
if any("Cannot invoke" in r[k] or "12.50" in r[k] for r in rows for k in r):
    bad.append("crash-report text leaked into the CSV")

print("\n".join(bad) or "neruina import ok")
sys.exit(1 if bad else 0)
