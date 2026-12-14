<p align="center">
  <img src="assets/icon.svg" width="112" alt="DatabaseMC icon: a grass block whose layers look like database disks">
</p>

<h1 align="center">DatabaseMC</h1>

<p align="center">
  Measured, per-mod data for optimizing Minecraft Java modpacks.
  <br>
  <sub>RAM weight · client/server side · conflicts · error signatures · gotchas</sub>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-5fa04e?style=flat-square"></a>
  <img alt="Loaders: Forge, NeoForge, Fabric" src="https://img.shields.io/badge/loaders-Forge%20%C2%B7%20NeoForge%20%C2%B7%20Fabric-8b5e3c?style=flat-square">
  <a href="CONTRIBUTING.md"><img alt="Contributions welcome" src="https://img.shields.io/badge/contributions-welcome-c9a36b?style=flat-square"></a>
</p>

---

Gathered while optimizing real packs: how heavy each mod is, which side it runs on, which mods clash, and the gotchas that cost hours to find. Start each new pack from what is already known instead of re-testing everything.

> [!NOTE]
> This repo holds **data**. The full method (how to measure, test and decide) is kept in separate private notes; [`METHOD.md`](METHOD.md) and [`SHADERS.md`](SHADERS.md) summarize what the numbers mean so the data can be read on its own. Pack names (`kitchensink`, `smp121`) are neutral labels for the packs measured.

## Contributing

**Modpack makers, server admins and mod authors: your findings belong here.** Every conflict, side mistake, RAM figure or log line you add saves someone else the same hours of testing.

- **No Git needed:** [open an issue](../../issues/new/choose) and pick a form (conflict or crash, mod fact, error signature, host notes, correction). Leave empty what you do not know.
- **Comfortable with Git:** edit the CSV in `data/` and open a pull request. CI validates it.

Read [CONTRIBUTING.md](CONTRIBUTING.md) for what makes a good entry, and never post IPs, passwords or player names.

## Layout

```
data/
  mods.csv                    one row per mod jar: side, content counts, weight, pack state
  mod-notes.csv               per-mod facts with evidence (RAM, deps, gotchas, FPS...)
  conflicts.csv               mod pairs that crash, clash, duplicate or hide a dependency
  flags.csv                   mods to avoid: fake, AI-generated, redundant, harmful, stale, ineffective
  baselines.csv               recommended base mods per loader + MC version (tiers)
  shaders.csv                 measured FPS per shader, pack and GPU
  measured-groups-<pack>.csv  live-heap cost of groups of mods in one pack
  mod-cost.csv                measured live heap of one mod added to a minimal pack (with its required deps)
  side-tool-checks.csv        side verdicts of an external tool compared with mods.csv
  cases.csv                   real problems: symptom, evidence, cause, action, result
  error-signatures.csv        regexes for common loader/JVM errors (read by `mcscan log`)
  environments.csv            the machines measurements come from
  modpacks.csv                packs worked on
  sources.csv                 external sources and tools: license, last read, kept or dropped
  neruina-reports.csv         ticking errors reported through Neruina, one row per distinct stack trace
  neruina-reports-skipped.csv Neruina issues that gave no row, and why
docs/
  diagnosis-loop.md           order of work and guard rules
  plan-review.md              what was adopted or rejected from the 2026-12-07 expansion plan
  test-plan.md                what still has to be proven
tests/fixtures/errors/        one sample log per signature
tests/fixtures/neruina/       synthetic Neruina issues for the importer test
packs/<pack>.md               write-up of one pack: what was disabled, results, conclusions
hosts/<host>.md               one file per server host (Kinetic, BisectHosting, Play.hosting): panel, API, SFTP,
                              RCON, startup limits, problems seen. Start at hosts/README.md
scripts/
  Count-JarContent.ps1        counts blockstates/models/textures per jar, rebuilds weight_score
                              (uses a faster mcscan.exe when present; same numbers)
  Measure-LiveHeap.ps1        live heap of a running game (jcmd GC.class_histogram)
  Test-DataCsv.ps1            validates every CSV in data/ (column count, enum values)
  test_signatures.py          each fixture must hit its own signature and no other
  modrinth_check.py           declared incompatibilities and side labels of a mods folder, by file hash
  neruina_import.py           imports Neruina auto-reports from GitHub into data/neruina-reports.csv
  test_neruina_import.py      offline check of the importer on tests/fixtures/neruina/
METHOD.md                     what the measured numbers mean + where the method lives
SHADERS.md                    shader findings in short + pointers
assets/icon.svg               repo icon (assets/icon-512.png for avatars and previews)
```

## How to query

PowerShell 5.1:

```powershell
$mods = Import-Csv data\mods.csv
# heaviest mods by content
$mods | Sort-Object {[int]$_.weight_score} -Descending | Select-Object -First 15 mod_id, weight_score, side
# mods that must stay on both sides, or need a manual side review
$mods | Where-Object side -eq 'review' | Select-Object mod_id, side_source, side_note
# everything known about one mod
Import-Csv data\mod-notes.csv | Where-Object mod_id -eq 'modernfix' | Format-List
# conflicts touching the mods of a pack folder
$ids = (Import-Csv data\mods.csv).mod_id   # or the ids of the new pack
Import-Csv data\conflicts.csv | Where-Object { $ids -contains $_.mod_a -or $ids -contains $_.mod_b }
```

Git Bash works too for quick looks (`grep -i '^chipped,' data/*.csv`), but fields with commas are quoted, so prefer `Import-Csv` for column work.

## Columns and allowed values

All CSVs: UTF-8 without BOM, LF line endings, comma separated, a field is quoted only when it contains a comma, a quote or a line break. Lists inside a field use `;`. Empty means unknown. Run `scripts\Test-DataCsv.ps1 -Dir data` after every edit: every row must have the header's column count.

Shared columns use the same names everywhere: `mod_id` (the loader's mod id), `mod_version`/`version`, `mc_version`, `loader`, `pack`.

| Column | Values |
|---|---|
| `loader` | `forge`, `neoforge`, `fabric`, `quilt`; `none` for something that is not a mod (resource pack, datapack). In `conflicts.csv` the column is `loaders` and may list several with `;`. General `mod-notes.csv` rows (empty `pack`, from a curated guide) may also list several with `;`, or `any`, and use a range in `mc_version` |
| `mods.side` | `both`, `client`, `server`, `review` (not decided). Library mods follow their dependents: see the rule below the table. `both` does not always mean required on both: read `side_note` |
| `mods.side_source` | `modrinth` (project labels, matched by sha1; sometimes wrong), `jar-content` (registers blocks, items or data, so both sides), `jar-hint` (`displayTest` or client-only mixins suggest client-only; check before removing from a server), `jar-deps` (library: decided from the `mods.toml` dependencies of the mods in the pack), `none` (no signal, so `side = review`) |
| `mods.in_pack_<pack>` | one column per pack: `active`, `disabled-lot<N>` (disabled in bulk lot N, see the pack write-up), `removed`; empty = not in that pack |
| `mods.weight_score` | `blockstates + item_models` |
| `mod-notes.topic` | free tag; reuse an existing one: `ram`, `dependency`, `performance`, `fps`, `compat`, `config`, `startup`, `gotcha`, `error`, `worldgen`, `testing`, `log`, `ui`, `duplicates`, `distribution`, `stability`, `side` |
| `conflicts.type` | `crash`, `incompatible`, `duplicate`, `redundant`, `performance`, `dependency` (a hidden requirement that looks like a conflict when one side is removed) |
| `conflicts.confidence` | `tested` (seen in one of our packs), `verified-in-source` (read in the mod's code), `reported` (public bug report), `documented` (mod page or curated list such as UsefulMods or the PTFE MC-Optimization-Guide), `inferred` (deduced, no report), `unverified` (open question, test first) |
| `conflicts.mc_versions` | a version, a range (`1.16-1.19`, `1.21+`, `1.20.x`) or `any` |
| `flags.flag` | `fake` (claims to optimize, does nothing or is a copy), `ai-generated`, `redundant` (another mod in the base already does it), `harmful` (breaks things or slows down), `stale` (abandoned, superseded), `ineffective` (measured no gain). Empty `mod_id` = match by normalized `name` |
| `flags.loaders`, `baselines.loader` | as `loader` above; `flags.loaders` may list several with `;` or `any` |
| `baselines.tier` | `core` (always), `optional` (usually worth it), `user` (the user's own picks), `situational` (only for some packs), `tool` (diagnostic, not shipped) |
| `baselines.side` | `both`, `client`, `server` |
| `shaders.fps_avg`, `fps_1pct_low` | `min-max` of two 15 s benches at the same spot |
| `mod-cost.side_measured` | `client` (client with its own singleplayer world, so server data counts too) or `server` (dedicated server). `delta_mb` = median `with_mod_mb` - median `baseline_mb`; `spread_mb` = the larger max-min of the two arms; `mod_id` of an arm with only libraries joins their ids with `+` |
| `neruina-reports.cause_type` | what Neruina suspended: `entity`, `block_entity`, `block_state`, `item_stack`, `unknown` |
| `neruina-reports.trace_id` | first 12 hex of the SHA-1 of the exception class + the first 15 stack frames, line numbers, jar names and lambda/mixin-handler numbers removed. Same trace, same row |
| `neruina-reports.mod_ids` | mods Neruina suspected (from its issue title), `;` list. A suspect is not proof: libraries in the trace are listed too |
| `neruina-reports.top_frame` | first frame outside Java, Minecraft, the loaders and Neruina (a mixin handler counts as the mod's), as `class.method` |
| `neruina-reports.mod_versions` | `modid@version` of the suspected mods, from the report's mod list |
| `neruina-reports.issues`, `source` | issue numbers in Bawnorton/NeruinaAutoReports; `source` links the first one |
| `neruina-reports-skipped.reason` | `no_report` (no crash report in the issue), `no_stack_trace` (report without a trace), `gist_failed` (the report is in a gist that did not load; retried on the next run) |

**Library side rule.** A library's side follows the mods that depend on it: it is optional on each side and required only where a dependent mod is installed. Example: CreativeCore runs on client or server; with only AmbientSounds (client-only) installed, the server needs neither. So `side` of a library is true for the pack it was checked in: recheck the dependents (`mods.toml`) in every new pack. Do not leave an unused library on a server without checking its network channel: some reject clients that lack the mod.

## How to read the numbers

Three kinds. Never mix them up:

- **counted:** blockstates, item models and textures straight from the jar. Exact for that mod version.
- **measured:** live heap from a real session (`measured-groups-*.csv`), FPS (`shaders.csv`). Exact for that pack and mod set. Group savings do **not** add up: shared costs (JEI, tags, recipes) disappear only once.
- **estimated:** per-mod RAM in the pack write-ups, derived from group measurements. Ranking only.

`weight_score` spots block-variant mods well (Chipped 13,968, Decocraft 7,976, Wallpapercraft 4,881) but misses item-heavy mods with few blocks (Silent Gear) and mods whose weight is code or runtime data (Cobblemon's JS battle engine, GeckoLib animations).

Before leaving a "client-only" mod off a server, or a "server-only" mod off a client, check that it does not register items, blocks or network packets. One "optional on client" mod registered items and blocked login.

## Neruina auto-reports

[Neruina](https://github.com/Bawnorton/Neruina) (MIT) stops an entity, block entity, block or item that throws every tick from crashing the world, and its in-game **Report** button opens an issue in [Bawnorton/NeruinaAutoReports](https://github.com/Bawnorton/NeruinaAutoReports) with the crash report. `scripts/neruina_import.py` reads those issues through the GitHub API and keeps one row per distinct stack trace in `data/neruina-reports.csv`: suspected mods, what ticked, exception class, the first mod frame, versions, loaders, report count, dates and the issue link.

- **What it covers:** ticking errors only, from players who pressed Report. No startup crashes, mixin failures, OOMs or conflicts between two mods unless one of them threw while ticking.
- **What it keeps:** facts and links. NeruinaAutoReports declares no license, so no crash-report text is copied. Exception messages, positions, entity names and full mod lists stay out: they can hold player or world details.
- **Confidence:** a row is a public report (`reported` in `conflicts.csv` terms). Before turning a row into a conflict or a mod note, open the issue and check the trace.
- **How it runs:** the `Import Neruina reports` workflow runs every Monday (or by hand from the Actions tab) and opens a pull request when there is something new. By hand: `python scripts/neruina_import.py` (new issues only) or `--full` (everything). Set `GITHUB_TOKEN` to raise the API limit from 60 to 5,000 calls an hour.

## Adding a whole pack (maintainers)

For a full pack study. Single facts go through an issue or a small PR (see [Contributing](#contributing)).


1. `scripts\Count-JarContent.ps1 -ModsDir <pack>\mods -Csv counts.csv`, then merge new versions into `data/mods.csv` (key: `mod_id` + `version` + `mc_version` + `loader`) and add an `in_pack_<pack>` column.
2. Optimize the pack (static weight ranking first, then live-heap A/B per group; see `METHOD.md`).
3. Add measurements to `data/measured-groups-<pack>.csv`, facts to `data/mod-notes.csv`, shader runs to `data/shaders.csv`, conflicts to `data/conflicts.csv` and a write-up to `packs/<pack>.md`.
4. `scripts\Test-DataCsv.ps1 -Dir data`, commit, push.

## Packs so far

| Pack | MC / loader | Mods | Write-up |
|---|---|---|---|
| kitchensink | 1.20.1 / Forge 47.4.28 | 362 jars in `mods.csv` (340 active, 21 disabled in lots 1-2, 1 removed) | [packs/kitchensink.md](packs/kitchensink.md) |
| smp121 | 1.21.1 / Fabric (hosted server) | 110 jars | [packs/smp121.md](packs/smp121.md) |

## External sources

See [`data/sources.csv`](data/sources.csv). Re-read a mined source when it changes. Check the license before taking anything: facts can be rewritten with credit, GPL/AGPL/NC text cannot be copied into this repo.

## License

Everything here (data, text and scripts) is under the [MIT License](LICENSE): use it in your mods, launchers, tools and sites, commercial or not. Third-party names and labels stay under their owners' terms.

**Using the data?** Please link back to DatabaseMC (for example *"Mod data from [DatabaseMC](https://github.com/evertho1/DatabaseMC)"*), or use **Cite this repository** in the sidebar. It is not a legal requirement beyond the MIT notice, but it helps more people find the project and add what they know.
