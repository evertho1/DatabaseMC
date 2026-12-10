# Review of the 2026-12-07 expansion plan

The plan (written by another assistant, 8,908 lines) proposed turning this repo into a public database and an autonomous optimizer. **The whole plan was read by 10 readers** (contiguous line ranges, every line once). About 254 of roughly 2,900 links were opened at the source (GitHub API, Modrinth API, local runs, OpenJDK source), plus about 45 extra reads by the consolidator. Pages that needed a real browser were read in Chrome on 2026-12-07 (JEP 519, mcmod.cn post 6806, the CurseForge lithium-forge page); Reddit was refused by the Chrome extension (safety restriction, even logged in); the 4 Reddit cases were read on 2026-12-08 through the Arctic Shift archive (skill `pesquisa.py rd-thread`) and became `reported` rows. Nothing third-party was installed except portable Temurin 17 and 25 JREs used for test T-4.

The per-reader detail files were working notes and are not published; what came out of them is below and in the [test plan](test-plan.md).

## Adopted

| Item | Where |
|---|---|
| Rename to DatabaseMC; MIT for code, CC BY 4.0 for data (changed 2026-12-10: MIT for everything) | repo |
| Error signatures with one fixture each | `data/error-signatures.csv`, `mcscan log` |
| Cases with evidence and result | `data/cases.csv` |
| Environment, pack and source tables | `data/` |
| Guard rules (opposite OOM fixes, no summed savings, host before mods) | `docs/diagnosis-loop.md` |
| Modrinth hash lookup for incompatibilities and sides | `scripts/modrinth_check.py` |
| **Method rules M-1..M-18** (JVM flag lint, host JVM flags, memory fix direction, infra is not a mod, render OOM, `provides`, spark traps, Moonrise and ModernFix compat, precedence, fixtures, confirmed vs hypothesis, risk tiers, expectations, what to report, jar versions, client-only mods) | skill `references/` (erros-comuns, jvm-diagnostico, servidor-hospedado, performance, lados-e-metadados, mods-otimizacao, regras-de-trabalho) |
| **8 new error signatures** (3 `jvm_*`, ModernFix watchdog, FerriteCore neighbor table, feature order cycle, render buffer overflow, ImmediatelyFast x Iris) with fixtures; 48 signatures ok | `data/error-signatures.csv`, `tests/fixtures/errors/` |
| **New rows**: 13 baselines, 21 conflicts, 8 flags, 27 + 3 mod-notes, 22 + 4 sources | `data/` |
| **Corrections 1-19** (Moonrise flag row deleted; canary/radium now `incompatible`; sources licenses and status) | `data/` |
| **B-1 as `Test-JvmFlags.ps1`** (flags against each Java, ok / ignored / fatal) and the T-4 matrix | skill `scripts/`, [test-plan](test-plan.md) |

## Rejected, and why

| Item | Reason |
|---|---|
| Fork `modrinth-mcp` as the core | One week old; bisect and crash parser have real flaws; `mcscan` already does both better |
| Birdflop dataset | No license; metadata only, no call trees, so no per-mod cost |
| ModDex API | Non-commercial terms |
| bad-mod-tags | 23 entries, stale |
| Hugging Face datasets, ForgeBench, training a model | Aimed at writing mod code or trivia, not at optimizing packs |
| Bulk graph of 1,000+ compatibility edges | Check each pack on demand instead; most edges would never be used |
| `weight_score_v2` with invented coefficients | No data to fit them |
| Copying rules from HMCL, MCLA, Crash Assistant, One Bug Among Us, Hassium | GPL, AGPL, all rights reserved |
| **Newly rejected (2026-12-07):** Mods Optimizer database as a side seed | 346 ids, 25 overlap with kitchensink, 1-2 disagree; worse than `mods.csv` |
| Observable Remake, LoadModer, Benchmark-Serverside, MeowIce flags, spark-profiler-mcp, NotEnoughMods JSON, Paper-only guides, host RAM-per-pack tables | Wrong loader, no license, one-build tools or too small to matter (see sources.csv) |
| The Moonrise `harmful` flag | Moonrise's own page lists Lithium and FerriteCore as compatible; replaced by conflicts rows |
| The plan's ZGC recipe with `UseCompactObjectHeaders` for "Java 21+" | Fatal on 17 and 21 (tested) |
| Optional columns (`fixed_in`, `last_verified`), binary-reduction bisect, mcmod.cn crawl, FTB-Modpack-Issues miner | Idea only (actions B-9..B-13), not built; no schema change here |

## Postponed until a public release is wanted

Community files, issue forms, branch protection, CI, website, Zenodo DOI, moving the full method out of the private skill, extra columns on existing CSVs. **Before going public, the git history must be rewritten:** `hosts/` and `packs/` commits contain a real server address, node name and ports.
