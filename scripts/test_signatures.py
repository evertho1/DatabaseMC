#!/usr/bin/env python3
"""Every fixture in tests/fixtures/errors/<signature_id>.log must hit its own signature and no other.

Runs the real matcher (`mcscan log --sigs`), so the regexes are checked exactly as used.
    python scripts/test_signatures.py [path/to/mcscan.exe]
"""
import csv, json, pathlib, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent
db = root / "data" / "error-signatures.csv"
default = pathlib.Path.home() / ".claude/skills/minecraft-modpack/scripts/bin/mcscan.exe"
mcscan = sys.argv[1] if len(sys.argv) > 1 else str(default)

ids = [r["signature_id"] for r in csv.DictReader(db.open(encoding="utf-8", newline=""))]
bad = [f"duplicate signature_id: {i}" for i in sorted(set(ids)) if ids.count(i) > 1]
for sig in ids:
    fixture = root / "tests" / "fixtures" / "errors" / f"{sig}.log"
    if not fixture.exists():
        bad.append(f"{sig}: no fixture")
        continue
    out = subprocess.run([mcscan, "log", str(fixture), "--sigs", str(db), "--json"],
                         capture_output=True, text=True, encoding="utf-8", check=True)
    hits = [p["id"] for p in json.loads(out.stdout)["problems"] if p["source"] == "db"]
    if hits != [sig]:
        bad.append(f"{sig}: matched {hits}")
print("\n".join(bad) if bad else f"{len(ids)} signatures ok")
sys.exit(1 if bad else 0)
