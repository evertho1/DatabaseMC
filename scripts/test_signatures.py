#!/usr/bin/env python3
"""Every fixture in tests/fixtures/errors/<signature_id>.log must hit its own signature and no other.

Uses the real matcher (`mcscan log --sigs`) when it is available, so the regexes are checked
exactly as used. Without it (CI, contributors), falls back to Python's `re` on the whole file,
which gives the same results on the current set.
    python scripts/test_signatures.py [path/to/mcscan.exe]
"""
import csv, json, pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent
db = root / "data" / "error-signatures.csv"
default = pathlib.Path.home() / ".claude/skills/minecraft-modpack/scripts/bin/mcscan.exe"
mcscan = sys.argv[1] if len(sys.argv) > 1 else str(default)

rows = list(csv.DictReader(db.open(encoding="utf-8", newline="")))
ids = [r["signature_id"] for r in rows]
use_mcscan = pathlib.Path(mcscan).is_file()
bad = [f"duplicate signature_id: {i}" for i in sorted(set(ids)) if ids.count(i) > 1]
for sig in ids:
    fixture = root / "tests" / "fixtures" / "errors" / f"{sig}.log"
    if not fixture.exists():
        bad.append(f"{sig}: no fixture")
        continue
    if use_mcscan:
        out = subprocess.run([mcscan, "log", str(fixture), "--sigs", str(db), "--json"],
                             capture_output=True, text=True, encoding="utf-8", check=True)
        hits = [p["id"] for p in json.loads(out.stdout)["problems"] if p["source"] == "db"]
    else:
        text = fixture.read_text(encoding="utf-8", errors="replace")
        hits = []
        for r in rows:
            try:
                if re.search(r["pattern"], text):
                    hits.append(r["signature_id"])
            except re.error as e:
                bad.append(f"{r['signature_id']}: bad regex ({e})")
    if hits != [sig]:
        bad.append(f"{sig}: matched {hits}")
bad = list(dict.fromkeys(bad))
print("\n".join(bad) if bad else f"{len(ids)} signatures ok ({'mcscan' if use_mcscan else 'python re'})")
sys.exit(1 if bad else 0)
