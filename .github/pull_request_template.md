## What this adds or changes

<!-- e.g. "Conflict: Embeddium 0.3.31 + ETF 7.0.2 crash at startup on Forge 1.20.1" -->

## Evidence

<!-- How you know: your test (versions, pack size, -Xmx), a bug report link, the mod's code, a wiki page. -->

## Checklist

- [ ] Versions filled in (mod, Minecraft, loader)
- [ ] Confidence matches the evidence (`tested` only for what I saw myself)
- [ ] `scripts/Test-DataCsv.ps1 -Dir data` passes (CI runs it too)
- [ ] New error signature: fixture added at `tests/fixtures/errors/<id>.log`, `scripts/test_signatures.py` passes
- [ ] No IPs, hostnames, ports, passwords, API keys, player names or real server/client names
- [ ] Facts written in my own words (nothing copied from GPL/AGPL/NC sources)
