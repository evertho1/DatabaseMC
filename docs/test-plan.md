# Test plan

Merged on 2026-12-07 from the earlier T1-T6 and section C of the plan review notes. One table, ranked by value per hour: crash or boot failure avoided first, then hosted-server fixes, then measured FPS/RAM/TPS wins, then data hygiene. Stop a test at the first useful result; none should pass 1h30. "Was" gives the old id (T1-T6 here, T-n in the actions file).

| Rank | Was | Question | How | Pass | Time | State |
|---|---|---|---|---|---|---|
| 1 | T-4 | Is the JVM flag matrix right on Java 17, 21 and 25? | Test-JvmFlags.ps1 with the flag list of the java-version note plus Aikar's set | matches the note | 15 min | **done 2026-12-07**, see results below |
| 2 | T1 | Do the new signatures name the right cause on real failures? | Local server, break it on purpose 8 ways (missing dependency, duplicate jar, wrong loader jar, client mod on server, port in use, 512 MB heap, wrong Java, corrupt jar); run `mcscan log` | >= 7 of 8 named, no wrong fatal verdict | 1h | **done 2026-12-08**: passed (7 of 8) after the fixes, see results below |
| 3 | T-2 | Where do JVM flags really go on each host? | Read the Startup tab and spark platform JVM args on Kinetic, BisectHosting, play.hosting; record in hosts/*.md | one verified line per host: flags editable, user_jvm_args.txt read, effective Xmx | 15 min per host | **done 2026-12-08**: one verified line per host |
| 4 | T-3 | Does spark `--engine java` / `backgroundProfilerEngine=java` stop the SIGSEGV on a Java 22+ Linux host? | Restart smp121 with the config, run a 5-minute profile | no SIGSEGV, profile loads in the spark MCP | 20 min | **done 2026-12-08**: passed on Java 25 with `--force-java-sampler` (spark has no `--engine`), see results below |
| 5 | T-5 | Is a panel force-kill a 137? | On a test server, stop with a hung process or use Kill; read the console exit line and Wings crash.go | documented per host; adjust rule M-3 | 15 min | **done 2026-12-08** (from source, nothing killed): a panel Kill is not reported at all |
| 6 | T6 | Did the smp121 fixes work? (needs host access) | Count `Can't keep up` and watchdog crashes since 2026-12-07 | closes two `unknown` rows in cases.csv | 15 min | **done 2026-12-08**: crashes fixed, lag not fixed |
| 7 | T-1 | NVIDIA `--enable-native-access net.minecraft.client.main.Main` on Forge 1.20.1 | HeadlessMC visual bench on kitchensink (RTX 3050 laptop), same scene with 100+ mobs, 3 runs per arm | median FPS +15% or more, no startup error | 40 min | **done 2026-12-08**: failed (no gain), see results below |
| 8 | T-7 | Java 21 vs Java 25 + CompactObjectHeaders on a test server | Pack without Accessories (it fails on 25); heap after GC via jcmd, boot time, mod error list, 3 runs | no load failure and 3% or more lower post-GC heap | 1 h | **done 2026-12-08**: passed (-7.9%), see results below |
| 9 | T-6 | FerriteCore and ModernFix heap delta on a big Forge pack | kitchensink live-heap A/B (jcmd class histogram, same Xmx) with and without FerriteCore; then dynamic_resources on/off | a measured delta in measured-groups (none exists today) | 45 min | **done 2026-12-08**: passed, see results below |
| 10 | T-8 | ServerCore dynamic controller on a lagging hosted server | Enable `dynamic` with target-mspt 35 on smp121, compare MSPT p95 over 30 min with spark | p95 down and no gameplay complaint | 1 h | **closed 2026-12-08**: already enabled and idle; MSPT p95 never near 35 |
| 11 | T3 | What does one mod cost? (new `mod-cost.csv`) | Minimal pack + one mod at a time: Silent Gear, Botania, Create, Twilight Forest; 3 runs, median | spread between runs < 150 MB; compare with the estimates in packs/kitchensink.md | 1h30 | **done 2026-12-08**: passed; the estimates are far too high for a mod on its own, see results below |
| 12 | T-10 / T2 | Does Modrinth `environment` change side decisions? | modrinth_check.py (B-8) on the 362 jars of kitchensink; boot-test the disagreements on a server | finds >= 1 wrong or `review` side that the boot confirms; no automatic change | 30-45 min | **done 2026-12-08**: passed, static proof instead of a boot |
| 13 | T-9 | Vanilla `/jfr start|stop` through RCON on the local dedicated server | Run on the local test server, look for the .jfr and summary in `debug/` | file produced; per-stage chunkgen numbers readable | 15 min | **done 2026-12-08**: passed |
| 14 | T4 | Is a spike table per spark window useful? | Run the smp121 autosave profile through the spark MCP | autosave stall visible without manual reading | 30 min | **done 2026-12-08**: passed |
| 15 | T5 | Is automatic bisect worth building? | Plant a two-mod conflict; time `mcscan bisect` + headless boot driven by a script | finds both with no manual step | 1h30 | **done 2026-12-08**: passed, see results below |
| 16 | T-11 | Eclipse MAT headless on an `.hprof` | `ParseHeapDump.sh dump.hprof org.eclipse.mat.api:suspects` on a kitchensink dump | retained size per package is more useful than the class histogram | 1 h | **done 2026-12-08**: passed, see results below |
| 17 | T-12 | Aikar above-12 GB variant vs base set | Self-managed test server with a 14 GB or larger heap, GC pause p99 and MSPT p95, 3 runs each | variant wins on both or is dropped | 1h30 | **inconclusive 2026-12-09**: this PC has 15.8 GB of RAM, a 14 GB heap cannot be measured; flags only checked, see results below. Postponed by the user to the far future (needs 24 GB+ RAM or a big hosted server) |
| 18 | new | Does undoing Embeddium's NVIDIA workaround bring back the driver-profile FPS gain (follow-up to T-1)? | 3 steps, stop at the first "no": (1) read Modkeel `client-bench.json`, compare only Embeddium runs with and without the arg (10 min, read-only); (2) on a kitchensink copy, turn off Embeddium's `NVIDIA_THREADED_OPTIMIZATIONS` workaround (option if any, else minimal patch) and bench FPS, 1% low and stutter with and without the arg, as T-1 (40-60 min); (3) only if (2) wins: a small mixin mod that disables the workaround and puts `net.minecraft.client.main.Main` on the process command line in-process before the GL context (no launcher edit) | step 2: median FPS +15% or more and 1% low not worse | 10 min + 1 h (+ mod) | **done 2026-12-09**: failed at step 2 (workaround off did not help), but the flag itself is a big win without Embeddium; see results below |

Not worth testing now: modrinth-mcp, TipCL (do not run it), model training.

## Results

### T-4: JVM flag matrix (2026-12-07, done)

Tool: `scripts\Test-JvmFlags.ps1` of the skill (`java <flag> -version` per flag, then the whole list together). Java: Temurin 17.0.21.1 and 25.0.5.1 JRE (portable zips from the official Adoptium release pages, SHA-256 checked against the Adoptium API) and Temurin 21.0.11 (installed). Cell = status/exit code. `ignored` = the JVM starts and prints a warning.

| Flag | Java 17 | Java 21 | Java 25 |
|---|---|---|---|
| `-XX:+UseCompactObjectHeaders` | fatal/1 (Unrecognized VM option) | fatal/1 | ok/0 |
| `-XX:+AggressiveOpts` | fatal/1 | fatal/1 | fatal/1 |
| `-XX:+ZGenerational` | fatal/1 | ok/0 | ignored/0 |
| `-XX:G1ConcRSHotCardLimit=16` | ok/0 | ignored/0 (support removed in 21.0) | fatal/1 |
| `-XX:G1ConcRefinementServiceIntervalMillis=150` | ok/0 | ignored/0 | fatal/1 |
| `-XX:+UseG1GC`, `-XX:+UseZGC`, `-XX:+UseShenandoahGC` alone | ok/0 | ok/0 | ok/0 |
| `-XX:-ZUncommit`, `-XX:TrimNativeHeapInterval=5000`, `-XX:+UnlockExperimentalVMOptions` | ok/0 | ok/0 | ok/0 |
| `--enable-native-access net.minecraft.client.main.Main` | ignored/0 (WARNING: Unknown module) | ignored/0 | ignored/0 |
| `-XX:+UseG1GC -XX:+UseZGC` together | fatal/1 (Multiple garbage collectors selected) | fatal/1 | fatal/1 |
| `-XX:+UseZGC -XX:+ZGenerational -XX:+UseCompactObjectHeaders -XX:+UnlockExperimentalVMOptions` together | fatal/1 | fatal/1 (CompactObjectHeaders) | ignored/0 (ZGenerational warning) |
| Aikar's standard set (Xms/Xmx, 20 G1 flags, Unlock, Dusing.aikars.flags), heap shrunk to 64M/256M for the test | ok/0 | ok/0 | ok/0 |

Result: the matrix matches the `java-version` note in mod-notes.csv in every cell tested (17, 21, 25). Nothing had to be corrected. Not run, still from source only: Java 23, 24 and 26 (ZGenerational unrecognized from 26; G1ConcRS* fatal from 24 is confirmed on 25 only).
Also: the plan's Chinese ZGC recipe (`UseCompactObjectHeaders` for "Java 21+") is fatal on 17 and 21, as in false-claims item 1.

### T1: broken servers vs signatures (2026-12-08, done)

Server: copy of the local test server, which is Fabric **1.20.1** (loader 0.20.1, 229 jars), not 1.21.1. `mcscan log` 0.4.0 on latest.log and the console output.

| # | Break | What happened | What fired (before the fixes) | Verdict |
|---|---|---|---|---|
| 1 | architectury removed | load refused | codex fabric.mod-dependency, skill.3, db fabric_missing_dependency | right |
| 2 | same jar twice | **boots**, Fabric keeps one copy | only harmless notes | nothing to name |
| 3 | balm-fabric swapped for balm-forge | Forge jar silently ignored, load refused | missing `balm`; codex and db also "wrong Minecraft version" from Statement's optional compatibility module | fixed: mcscan `wrong_loader_jar` names the Forge jar; the false verdict is gone |
| 4 | 44 real client jars added | **boots** | only harmless notes | no failure |
| 4b | built test mod that calls `class_310` | crash at entrypoint | codex fabric.entry-stage, db fabric_entrypoint_failure, jvm_missing_class (hint) | mod named, side not; fixed by fabric_missing_game_class |
| 5 | port taken by a listener | bind fails, process hangs | skill.2, db port_in_use (the crash report alone names nothing) | right |
| 6 | -Xmx512M | stalls at spawn preparation | latest.log: nothing; console: skill.7 only | fixed by oom_uncaught_handler (console only) |
| 7 | Java 17, then Java 25 | **both boot** (17 is correct for 1.20.1) | only harmless notes | no failure |
| 7b | test mod compiled for Java 21, run on 17 | crash at entrypoint | codex fabric.entry-stage, db java_class_version, skill.6 | right |
| 8 | balm jar cut in half | load refused | codex fabric.corrupt-mod-file, db corrupt_jar_zip | right |

Score after the fixes: **7 of 8** named (1, 3, 4b, 5, 6, 7b, 8), no wrong fatal verdict left in these cases. Case 2 cannot fail on Fabric.

Changed: new `oom_uncaught_handler` and `fabric_missing_game_class`; `fabric_wrong_minecraft_version` now skips mod names ending in "Module"; `jvm_missing_class` no longer covers `net/mi...` classes.

mcscan change (same day): `log` drops Codex's wrong-Minecraft verdict for `... Compatibility Module` entries, and when Fabric reports a missing dependency it looks for a Forge/NeoForge-only jar with that mod id in the mods folder (`--mods`, default `../mods` of the log). The log has no line for the ignored jar, so there is no DB signature and a log alone cannot name it. Case 3 was re-checked on the saved evidence lines plus a rebuilt mods folder, not on a new boot.

### T6 (rank 6): smp121 fixes (2026-12-08, done)

No watchdog crash since C2ME went out (3 sessions, 3.7 h up, 3.4 h with players). Autosave stalls remain: 15 `Can't keep up`, worst 74.3 s. `smp121-c2me-deadlock` = fixed, `smp121-autosave` = partial. Table in [packs/smp121.md](../packs/smp121.md). Short sample: it does not prove the deadlock can never return.

Follow-up 2026-12-09 UTC (closes the autosave case): 50 min with 1 to 2 players gave 4 `Can't keep up` (7.6, 48.6, 2.3, 78.9 s), all on the 10-minute autosave. The lag stays; it is the host's. Details in [packs/smp121.md](../packs/smp121.md).

### T-9 (rank 13): vanilla JFR over RCON (2026-12-08, done)

Local test server (Fabric 1.20.1). `jfr start` over RCON works and writes `debug/server-<time>.jfr` (5.2 MB for 61 s) plus `debug/jfr-report-server-<time>.json`.
- `chunkGen` has count, total, average and percentiles per stage. In this run (206 full chunks, 101 s of worker time): structure_starts 40.6 s, noise 35.7 s, surface 7.0 s, biomes 6.6 s, features 4.2 s.
- **Do not generate with big `forceload` areas.** Three 256x256-block areas in one RCON call held the main thread for 60 s and the watchdog killed the server. The JFR files were still written on shutdown, and `world/data/chunks.dat` kept no forced chunk.
- Because no tick finished, `serverTick` and `cpuPercent` came out empty. Use small areas or Chunky when those are wanted.

### T-10 / T2 (rank 12): Modrinth environment vs our sides (2026-12-08, done)

`modrinth_check.py` on 358 jars of kitchensink (the folder holds 358 now, not 362): 262 found, 96 not found, 0 declared incompatible pairs. 247 are in mods.csv, all with `side_source=modrinth`, so most agreement is circular. No server was booted: the `mods.toml` dependencies settle the cases below (Forge refuses to load a mod without its mandatory dependency). Nothing in data/ was changed.

| Jar | Modrinth `environment` | mods.csv | What the jars say |
|---|---|---|---|
| structure_pool_api 1.2.1 | client_and_server | server | **mods.csv is wrong**: archers, bards_rpg, jewelry, paladins and wizards require it with side BOTH, so the client needs it |
| geckolib 4.8.5 | client_only_server_optional | review | **Modrinth is misleading**: ars_nouveau, occultism, naturalist, allthemodium and others require it on the server. Should be `both` |
| CreativeCore 2.12.42 | client_only_server_optional | review | only AmbientSounds (client) requires it: set to `client` |
| Prism 1.0.5 | client_only | review | only LegendaryTooltips (client) requires it: set to `client` |
| weaponmaster_ydm 4.2.3 | client_only_server_optional | review | no jar requires it; set to `both`, server optional |

Applied later on 2026-12-08, approved by the user: structure_pool_api and geckolib set to `both` in mods.csv.

The other three were resolved the same day with the library side rule (README):

- **CreativeCore: `client`.** Static: network channel accepts a server without it (client predicate always true) but a server with it requires the exact version from clients. No `DisplayTest` of its own.
- **Prism: `client`.** Static: no network channel, registries or event subscribers; the only mixin is in the `client` list; `DisplayTest` is `ANY` / always true. Nothing on the server side to run besides the empty mod setup.
- **weaponmaster_ydm: `both`, server optional.** Static: both channel predicates and the `DisplayTest` always return true; common mixin on `Player` and server events that send hotbar items and settings to nearby players. Boot: Forge 47.4.28 dedicated server on localhost with the three jars reached `Done` with no class loading error. Join with one side missing was not tested.

### T-2 (rank 3): where JVM flags go (2026-12-08, done)

| Host | Flags editable | `user_jvm_args.txt` | Effective heap seen | Source |
|---|---|---|---|---|
| play.hosting | no | not read (`-jar` start) | `-Xmx2048M` on 3 GB | spark profile |
| Kinetic | yes (presets, flag builder) | not read (file absent, server starts) | `-Xmx16408M` on 18 GB | spark profile |
| BisectHosting | yes (start and end fields) | not in a Fabric start; Forge unverified | `-Xmx8192M` on 8 GB | crash report `JVM Flags` |

### T-3 (rank 4): spark java sampler (2026-12-08, done: passed)

- spark 1.10.109 has **no `--engine` flag** (nor does the current source). `--engine java` is silently ignored: the console says `(async)`. The right flag is `--force-java-sampler` (console says `(built-in java)`).
- Run: smp121 switched to Java 25 (Temurin 25.0.5.1+2, the same build as the old crash) with `backgroundProfilerEngine: "java"` in `config/spark/config.json`, then `spark profiler start --force-java-sampler`, stopped after 5.5 min, 1 player online.
- Result: **passed**. Booted on the first try; no SIGSEGV in `latest.log`, no new `hs_err_pid*`, core dump or crash report in about 11 min. The profile loads in the spark MCP and its metadata says Java engine.
- The background profiler also used the Java engine (a saved background profile has no `samplerEngine` field, which is the Java default; a known async background profile has `1`). So the config key works on its own for it.
- Control not repeated: the async engine was not run again (it would crash a live server). The comparison is the `hs_err` of 2026-11-25, where it crashed 10 s after boot. The spark jar now installed is dated 10 min after that crash, so the exact spark version that crashed is not confirmed.
- Side finding: the metadata of the earlier profile (`--engine java --only-ticks-over 500`) also says Java engine, so the line in packs/smp121.md calling it async looks wrong. Not changed here.
- Restored afterwards: original spark config (same SHA-256) and Java 21; healthy boot.

### T-5 (rank 5): is a panel force-kill a 137? (2026-12-08, done from source)

- Wings `Terminate` sets the state to `stopping` before sending SIGKILL, "to prevent crash detection from being triggered" (v1.11.0, v1.11.13 and develop, `environment/docker/power.go`). The stop timeout path calls the same function.
- So neither the Kill button nor a stop timeout prints `Detected server process in a crashed state` or `Exit code`. `crash.go` prints those only when the process died on its own while starting or running.
- Rule M-3 adjusted: an `Exit code: 137` line came from outside the panel (memory limit or the node). Not checked on forked panels by killing a server.

### T-8 (rank 10): ServerCore dynamic controller (2026-12-08, closed)

- `dynamic.enabled: true`, `target-mspt: 35` has been in the config since 2026-11-24 (the `.bak-tps` copy has it off). `/servercore reload` exists, so no restart is needed to change it.
- `servercore status`: every value at its maximum (mobcap 100 %, chunk tick, simulation and view distance 10).
- MSPT p95 was 7.7 to 10.4 ms (highest window median 20 ms). The controller has nothing to lower, and it cannot touch a stall inside a save. No before/after run was made.

### T4 (rank 14): spike table per spark window (2026-12-08, done)

- `get_health` lists `msptMax` per one-minute window. In the 61-window background profile the four windows over 20 s (69.9, 50.1, 55.9, 22.1 s) match the four `Can't keep up` lines of that hour to within 0.1 s. In the 15-minute run the 10.2 s window matches too. No extra tool is needed.
- The window id is the Unix time in minutes.
- Limit: the async profile does not hold the stall's stacks. Its Server thread total (3443 s) is about 200 s short of the wall time, the sum of the stalls. The java sampler does hold them.

### T-1 (rank 7): NVIDIA `--enable-native-access` flag (2026-12-08, done: no gain)

Copy of kitchensink (Forge 47.4.28, Embeddium 0.3.31, Java 17 `javaw.exe`), RTX 3050 laptop, driver 596.49, hidden window, 1280x720, render distance 8, no shader, `-Xmx6G`. Same world snapshot every run: 156 still mobs (cow, sheep, pig, villager, husk, creeper) on a platform, fixed spectator camera. Removed from the copy: Distant Horizons and Dynamic FPS; Cobblemon spawning off. Runs alternated off/on; each run = mean of two 30 s benches after 75 s of warm-up.

| Run | Flag off: FPS / 1% low | Flag on: FPS / 1% low |
|---|---|---|
| 1 | 83.3 / 27.0 | 72.0 / 25.4 |
| 2 | 71.1 / 25.4 | 76.8 / 23.8 |
| 3 | 81.0 / 25.8 | 85.2 / 27.4 |
| median | **81.0** / 25.8 | **76.8** / 25.4 |

- Result: **-5%** median, inside the run-to-run spread (71 to 85 in both arms). Pass needed +15%. Fail.
- No startup error: 6 of 6 joined the world; with the flag only `WARNING: Unknown module: net.minecraft.client.main.Main specified to --enable-native-access`. The process command line held the text only in the "on" runs.
- Probable reason (read in the jar, not A/B tested): Embeddium detects the NVIDIA card and switches threaded optimizations off itself, in all 6 logs (`NVIDIA_THREADED_OPTIMIZATIONS` workaround plus `secondary workaround`).
- Not covered: a Forge or NeoForge pack without Embeddium or Sodium (the case of the reported gain may differ), a visible window.

### T-6 (rank 9): FerriteCore and ModernFix heap delta (2026-12-08, done)

Headless client (HeadlessMC) on a copy of kitchensink, Forge 47.4.28, Java 17, `-Xmx7G`. Live heap = `jcmd GC.class_histogram` at the main menu, 60 s after `Game took`, 2 reads, 2 runs per arm in mirrored order.

| FerriteCore | `dynamic_resources` | Live heap, runs (MB) | Boot, 1st round (s) |
|---|---|---|---|
| on | on (pack as shipped) | 2572, 2572 | 174 |
| off | on | 3363, 3362 | 195 |
| on | off | 3579, 3579 | 184 |
| off | off | 5130, 5130 | 211 |

- FerriteCore saves **791 MB** with `dynamic_resources` on and **1551 MB** with it off. `dynamic_resources` saves **1007 MB** with FerriteCore and 1767 MB without. Both together: 2558 MB (half of 5130).
- Radium is in the pack and disables its own blockstate mixin when FerriteCore is present, so the FerriteCore number is net of that fallback (`FastImmutableTable` appears without it).
- No model id failed with `dynamic_resources` on that did not also fail with it off.
- Boot times of the 2nd round drifted up to 354 s, so only the 1st round is shown (one run: indicative).
- Removed from the copy (render or launcher-bound, they fail headless): LightSpeedRe, Ixeris, Distant Horizons, Embeddium and its dependents, Oculus, ImmediatelyFast, Flerovium, Entity Culling, gbf (needs the Sodium API).
- Not covered: heap in a world (with `dynamic_resources`, models load while playing, so the in-world saving is smaller: 531 MB in the earlier kitchensink run), FPS, stutter.

### T-7 (rank 8): Java 21 vs Java 25 + CompactObjectHeaders (2026-12-08, done)

Copy of the local test server (Fabric 1.20.1, `Loading 397 mods`), Temurin 21.0.11 and 25.0.5.1, `-Xms1G -Xmx5G` G1 with the start script's other flags minus `DisableExplicitGC`. Idle, no players, same world and config restored before each run, arms alternated. Heap read 60 s after `Done` with `jcmd GC.run`, then `GC.class_histogram` (JDK 21 jcmd attaches to the 25 JVM). Boot = process start to `Done`. 3 runs per arm, medians; the third arm (25 without the flag) was added to separate the flag from the Java version.

| Arm | Live heap, runs (MB) | Median | `GC.heap_info` used, median (MB) | Boot, median (s) | ERROR lines |
|---|---|---|---|---|---|
| Java 21 | 470.2, 471.7, 470.5 | **470.5** | 490.9 | 36.0 | 38 |
| Java 25 + COH | 433.4, 433.7, 433.1 | **433.4** | 453.1 | 35.9 | 38 |
| Java 25, no flag | 470.4, 470.5, 469.2 | 470.4 | 494.8 | 34.8 | 38 |

- Result: **passed**. No load failure; live heap **-7.9%** (-37 MB) with COH. Java 25 alone changes nothing, so the saving is the flag's. Boot time: no difference.
- Same set of ERROR lines in all arms (datapack parsing). New on 25: only netty's `sun.misc.Unsafe` deprecation warning.
- Removed from the copy: Accessories and SimpleHats (depends on it); spark's background profiler off; RCON off.
- The Accessories removal turned out unnecessary here: one extra boot with Fabric Accessories 1.0.0-beta.49 and SimpleHats on 25 + COH loaded 402 mods with no new error. The known failure is the Forge beta.48 jar.
- Not covered: players, chunk generation, TPS, GC pauses, process RSS, ZGC, Forge or NeoForge. 37 MB is small next to a 5 GB heap; the saving with more loaded chunks and entities was not measured.

### T-11 (rank 16): Eclipse MAT headless vs class histogram (2026-12-08, done)

Headless client on the T-6 copy of kitchensink (FerriteCore on, `dynamic_resources=true`), Forge 47.4.28, Java 17, `-Xmx7G`, main menu 60 s after `Game took`. Live heap 2573 MB (`GC.class_histogram`). Eclipse MAT 1.17.0 on Temurin 21, `-Xmx6g`. One run.

| | Class histogram | MAT |
|---|---|---|
| Time | 6 s | dump 11 s + parse with 2 reports 6.6 min + each later query batch 25-55 s |
| Disk | 15 MB text | 4.2 GB dump + 3.8 GB indexes (deleted afterwards) |
| Size shown | shallow | retained |

Top retainers (MB). "Shallow" = the histogram's classes of the same packages. Retained sets can overlap: do not add them.

| Owner | Retained (MAT) | Shallow (histogram) |
|---|---|---|
| `jdk.nio.zipfs` (jar file systems and in-memory channels) | 499 | 47 (`IndexNode`; the rest is anonymous `byte[]`) |
| `BlockState` (with FerriteCore maps) | 265 | 168 |
| TaCZ | 175 | 67 |
| Cobblemon + MoLang | 153 | 67 |
| ModernFix | 137 | 13 |
| Mixin + ASM | 137 | 62 |
| `net.minecraft.client.resources.model` | 136 | not isolated |
| GeckoLib + mclib | 80 | 59 |
| playerAnimator | 62 | 18 |
| Forge eventbus | 53 | 14 |
| Citadel (`com.github.alexthe666`) | 42 | 26 |

- Result: **passed**. Retained size per mod (`show_retained_set` on the mod's packages) and per class (dominator tree) is clearly more useful, and under 10 min is acceptable. In the histogram, byte arrays and other JDK classes are about 57% of the heap and belong to nobody.
- Leak Suspects: `TransformingClassLoader` 21% (all mods' static data) and 1434 `ZipFileSystem` instances 15.6%. 441 jar paths are open twice each; 562 instances have no plain path (98 MB, origin not identified).
- Not useful on Forge: `top_components` (every mod is in one classloader, 61%) and `dominator_tree -groupBy BY_PACKAGE` (only `net`, `cpw`, `jdk`...).
- A retained set misses data held by a mod's `static` fields, so it is a floor.
- Use: the histogram stays the A/B measure; MAT answers "who holds it". How-to: skill `references/jvm-diagnostico.md` section 3.
- Not covered: heap in a world, a leak over time, Fabric.

### T3 (rank 11): what does one mod cost? (2026-12-08, done)

Headless client (HeadlessMC), Forge 47.4.28, Java 17, `-Xmx4G`, only FerriteCore 6.0.1 + ModernFix 5.28.9 (kitchensink's configs) plus the tested mod. Fresh singleplayer world each run, `GC.class_histogram` about 40 s after the join. A client was used instead of a dedicated server because no Forge server was installed and the kitchensink estimates come from a client in a world. Rows: `data/mod-cost.csv`.

| Added | Live heap, 3 runs (MB) | Cost (median - 391) | Cost with `dynamic_resources=false` (1 run, base 418) | Estimate in kitchensink |
|---|---|---|---|---|
| nothing | 389, 401, 391 | - | - | - |
| Curios + Patchouli | 403, 398, 428 | 12 | -2 | - |
| Silent Gear (+ silentlib) | 397, 398, 396 | **6** | 10 | ~300 |
| Botania (+ Patchouli, Curios) | 423, 418, 438 | **32** | 49 | ~250 |
| Create | 535, 537, 531 | **144** (about 58 real) | 170 (about 84 real) | ~230 |
| Twilight Forest | 427, 417, 417 | **26** | 47 | ~210 |

- Result: **passed**. Largest spread 30 MB.
- The estimates are 4 to 50 times higher than the cost of the mod on its own (in-game defaults, no recipe viewer). Use them for ranking only, and not even the order holds: Silent Gear was first and is the cheapest here.
- **Headless artifact:** HeadlessMC keeps the render vertex buffers on the Java heap; a real client allocates them in native memory. With Create the `BufferBuilder` count goes 54 to 147 and 162 to 248 MB (Eclipse MAT, one dump each), so 86 of its 144 MB are not heap cost in a real game (the 58 and 84 are that subtraction). The `byte[]` totals show the other mods add under 10 MB of it.
- Probable reasons for the gap to the estimates (not tested): they split a whole group's saving by `weight_score`, so shared and cross-mod costs (recipes, tags, recipe viewer, addons) went to single mods; those groups were also measured headless.
- So this is a floor: no JEI/EMI, no other mods to make recipes with, empty inventory, Twilight Forest dimension never loaded.
- 3 of 29 starts crashed before any mod loaded (Forge early window, NPE on an `fml.toml` value); the retry worked.
- Not covered: a dedicated server, heap after playing, FPS.

### T5 (rank 15): is an automatic bisect worth building? (2026-12-08, done)

Copy of the local test server (Fabric 1.20.1, 229 jars) plus two tiny built mods that stop the boot only when both are installed (both claim the same id; simulated with a system property, not a real Minecraft registry): 231 jars. Driver: skill `scripts/autobisect.py` (`mcscan bisect` + headless boots with timeout). Java 21, `-Xmx5G`, throwaway flat world per boot.

| | Result |
|---|---|
| Culprits found | both, no manual step; the pair alone fails, each one alone boots |
| Boots / wall time | 23 / 19.7 min |
| Search boots per culprit | 8 and 8 (log2 of 231 = 7.9), plus 1 repeated step for an undeclared dependency |
| Other boots | 6: baseline, no-mods control, 1-candidate check, pair check, 2 necessity checks |
| Boot time | failing about 45 s, reaching `Done` 60 to 100 s |

- Result: **passed**. Worth building: `mcscan bisect` alone needs a hand answer per step and finds one mod of a pair per run.
- Four runs stopped before the passing one. Each stop was a real hazard of a large pack:
  1. The saved world uses BCLib's chunk generator, so it cannot load without BCLib. The driver now uses a throwaway world (`--world keep` for world-bound bugs).
  2. and 3. `mcscan` enabled an older bundled copy of a lib (resourcefullib, then midnightlib) and Fabric refused to start. Fixed: the highest copy provides the id.
  4. `polymorphic-tom` uses Tom's Storage without declaring it. The driver now learns the link from the missing class and repeats the step.
- A static check of every jar's dependency set also found Fabric dependencies ignored in jars that ship both `mods.toml` and `fabric.mod.json`, and dependencies of bundled mods: 38 unmet requirements before, 0 after.
- Rust: only the dependency logic went into `mcscan` (0.4.1: `--only`, `--need`, the fixes above; 30 tests pass; other `mods` fields unchanged on the 229 jars). The loop stays in Python: porting it is about half a day and would not shorten a run, which is almost all server boot time.
- Not covered: Forge or NeoForge launch (done in T5b below), lag or in-game bugs, client crashes, a real (not planted) conflict, a different failure that is not a missing class (the driver stops and says so).

### T5b: autobisect on Forge 1.20.1 and NeoForge 1.21.1 (2026-12-09, done)

Same method as T5, on two local dedicated servers. Forge 47.4.0 with 59 real jars taken from the Atlas Project instance (server-safe, closed under dependencies). NeoForge 21.1.268 with 52 popular NeoForge mods from Modrinth (Create, Cobblemon, Supplementaries, BoP, Waystones and others). Planted pair compiled against each loader's own FML: `plantpaira` throws in its constructor when `plantpairb` is loaded. Java 21, `-Xmx5G`, `--launch -Xmx5G @libraries/.../win_args.txt nogui`, throwaway flat world.

| | Forge 1.20.1 (61 jars) | NeoForge 1.21.1 (54 jars) |
|---|---|---|
| Culprits found | the pair, verified | the pair, verified |
| Boots / wall time | 18 / 11.4 min | 18 / 11.8 min |
| Search boots per culprit | 6 and 6 | 6 and 6 |
| Boot time | failing 22 to 55 s, good 28 to 60 s | failing 19 to 52 s, good 25 to 76 s |

- Result: **passed** on both, after three fixes. Without them the run gave a wrong answer or stopped:
  1. **Signature too generic.** Forge and NeoForge wrap every mod-loading error in one exception (`Mod Loading has failed`, `ModLoadingCrashException`), so any loading failure counted as the bug. On NeoForge a missing dependency led the search to Biomes O' Plenty. The driver now takes the crash report's `Exception message:` line, else its `Failure message:` line.
  2. **NeoForge dependencies read as optional.** FML 4 reads only `type` and defaults it to `required` (checked in the `loader-4.0.45` bytecode); `required=true` and `mandatory` are ignored. `mcscan` read BoP's `required=true` deps as optional, so `bisect --only` left TerraBlender and GlitchCore off. Fixed in `mcscan` (`jar.rs`; cache v3).
  3. **Language provider.** Cobblemon has `modLoader="kotlinforforge"` and no dependency on it, so with Kotlin for Forge off NeoForge refused it ("needs language provider"). `mcscan` now counts a non-built-in `modLoader` as a dependency (cache v4). The driver also learns links from "Mod X requires Y" and "needs language provider Y" lines, like the missing class of T5.
- With no pair planted, the same loop found two real problems with no manual step. Forge: Ghostwriter is client-only (it loads `Screen` on a dedicated server); `Classify-Mods` had marked it "both" because it is not on Modrinth. NeoForge: Cataclysm needs `lionfishapi`, which its Modrinth page does not list.
- `mcscan` 35 tests pass. The Fabric path is unchanged (the new reads only apply to `mods.toml`/`neoforge.mods.toml` and their log lines), but it was not re-run.
- Not covered: Forge 1.20.1 headless client (its early-window crash, see T3), NeoForge mods using `type="optional"` in a real conflict, packs above about 60 jars on these loaders.

### T-12 (rank 17): Aikar above-12 GB variant (2026-12-09, inconclusive)

- Limit: the PC has 15.8 GB of physical RAM (12 threads), 1.6 GB available at the time, three other test sessions running. A 14 GB heap plus about 2 GB of non-heap (mod-notes `ram` row) is more than the whole machine, so it would page to disk and the GC pause numbers would measure the disk, not the flags. No server was started. A heap of 12 GB or less does not answer the question, because the variant is only meant above 12 GB.
- Done instead (`java <flags> -Xms256M -Xmx14G -Xlog:gc+init -version`): the full Aikar set with the above-12 GB values (G1NewSizePercent=40, G1MaxNewSizePercent=50, G1HeapRegionSize=16M, G1ReservePercent=15, InitiatingHeapOccupancyPercent=20) starts with exit 0 and no warning on Temurin 21.0.11 and 25.0.5.1; Java 17 was not run (no 17 runtime found on this PC; the same flags pass there in T-4). The log shows region size 16M with the variant and 8M with plain G1 at 14 GB, so the variant does change the region size.
- No recommendation changes: keep the base set at 12 GB or less; above 12 GB the variant stays untested guidance from Aikar's post (the mod-notes row already says so), and ZGC remains the advice above about 12 GB. To close it: a host or a machine with 24 GB or more, the same pack and world, base vs variant at 14-16 GB, 3 runs each, GC pause p99 from `-Xlog:gc` and MSPT p95 from spark.

### T-18 (rank 18): Embeddium's NVIDIA workaround vs the driver-profile flag (2026-12-09, done: step 2 failed)

**Step 1 (Modkeel `client-bench.json`, 263 runs, read-only).** Forge 1.20.1 and NeoForge 1.21.1 runs split by `driver_arg`, entities scene (300 mobs), median FPS: baseline without Embeddium 47 -> 80 (Forge) and 54 -> 101 (NeoForge) with the arg. With Embeddium 0.3.31/Embeddium NeoForge, arg or not: 68-72 without, 70 with (Forge); 70 without, 69 with (NeoForge); Sodium 1.21.1 the same (69 vs 67). So the lab data already said the arg only helps when Embeddium/Sodium is absent. The lab has no run of Embeddium with its workaround disabled.

**Step 2 (our PC).** Minimal Forge 47.4.28 instance (Embeddium 0.3.31 + Oculus 1.8.0 only, no other mod), RTX 3050 laptop, driver 596.49, hidden window 1280x720, render distance 8, `-Xmx2G`, same fresh world: 156 still mobs (NoAI) on a platform, spectator camera, 40 s warm-up, 2 benches of 15 s per run, 2 runs per arm, arms interleaved. Workaround off = `mixin.workarounds.context_creation=false` in `embeddium-mixins.properties` (log line `Applying workaround` gone, checked in every run). Mean FPS of the 4 benches (1% low):

| Arm | Run 1 | Run 2 | Mean |
|---|---|---|---|
| Embeddium, no arg (E0) | 270 / 293 | 360 / 432 | 339 |
| Embeddium + arg (E1) | 255 / 331 | 452 / 456 | 374 (+10%) |
| Embeddium + arg + workaround off (E2) | 255 / 273 | 377 / 309 | 304 (-10%) |
| No Embeddium, no arg (V0) | 113 / 135 | 186 / 198 | 158 |
| No Embeddium + arg (V1) | 339 / 338 | 371 / 362 | 353 (+123%) |

- Result: **fail**. Pass needed +15% median FPS and 1% low not worse; the best Embeddium arm (arg on, workaround untouched) is +10%, and with the workaround off it is -10%. Both are inside the run-to-run spread (run 2 is about 40% faster than run 1 in every arm, the PC was loaded by other sessions in run 1). Step 3 (mixin mod) not done.
- **New finding, large and consistent:** without Embeddium the flag gives +123% (158 -> 353, both runs, 1% low 15-100 -> 113-188). It confirms the Modkeel claim on our card. So `--enable-native-access net.minecraft.client.main.Main` is worth adding to Forge/NeoForge client packs that do NOT have Embeddium/Sodium, and not worth adding when they have it.
- The thread probe (3 `nvoglv64.dll` threads) was the same in all arms, so it does not show the driver profile; only FPS does.
- Caveats: one GPU, 2 runs per arm, minimal pack (no 340 mods), 156 mobs; the flag line was confirmed in the process command line only in the arg arms. Java processes of other sessions were running during runs E1-r1 and V0-r1 (one heavy java each, free RAM 2.6-2.7 GB), which lowers those runs.

### T-19: the driver-profile flag with OptiFine (2026-12-09, done: pass)

Question: does `--enable-native-access net.minecraft.client.main.Main` give FPS on Forge 1.20.1 with OptiFine (which cannot be combined with Embeddium)? Same method as T-18: minimal instance, same world copy (156 NoAI mobs, `bench18:cam`, spectator), hidden window 1280x720, render distance 8, `-Xmx2G`, 40 s warm-up, 2 benches of 15 s per run, 2 runs per arm, arms interleaved (O0, O1, O0, O1), RTX 3050 laptop, driver 596.49, Temurin 21.0.11.

- **OptiFine does not load on Forge 47.4.28** (the T-18 build). OptiFine HD U I6 (the only 1.20.1 release besides I5; optifine.net lists it for "Forge 47.2.18") crashes at start with `NoSuchMethodError: ResourceLocation.parse(String)` in Forge's `ObjectHolderRegistry`: OptiFine ships its own patched `ResourceLocation` without the method newer 47.x builds call. So the O arms ran on **Forge 47.2.18** (a second instance, same world copy, same options), not 47.4.28. OptiFine loaded in every O run (log lines `[OptiFine] ...`, no Embeddium line); the flag was found in the process command line in O1 and absent in O0 (checked by regex on the command line, line not printed).
- Controls on the same session, on 47.4.28: E = Embeddium 0.3.31 + Oculus 1.8.0 (the T-18 pack), V = no render mod. Free RAM before runs 2.4-5.6 GB, no other java running (checked before every run).

Mean FPS of the 4 benches (mean of the 4 1% lows):

| Arm | Run 1 (b1 / b2) | Run 2 (b1 / b2) | Mean FPS | Mean 1% low |
|---|---|---|---|---|
| OptiFine, no arg (O0) | 315 / 315 | 352 / 358 | 335 | 140 |
| OptiFine + arg (O1) | 570 / 567 | 621 / 548 | 577 (+72%) | 150 (+8%) |
| Embeddium, no arg (E0) | 515 / 519 | 468 / 474 | 494 | 228 |
| Embeddium + arg (E1) | 509 / 508 | 432 / 456 | 476 (-4%) | 189 |
| Forge only, no arg (V0) | 224 / 255 | 249 / 248 | 244 | 104 |
| Forge only + arg (V1) | 490 / 464 | 463 / 425 | 461 (+89%) | 187 |

- Result: **pass** (O1 +72% over O0, needed +15%). 1% low: mean 150 vs 140, but not in every run: run 1 went 145 -> 184 (average of the two benches), run 2 went 134 -> 116, and O1-r2 had two frames of 146 and 212 ms (msMax). So "1% low not worse" holds on the mean and not on the worst run; treat the 1% low as unchanged, FPS as clearly up.
- Both runs of each arm agree on the direction and the gap (smallest O1 bench 548 vs largest O0 bench 358). It repeats T-18: flag on = about 2x without Embeddium (V +89% here vs +123% in T-18) and nothing with Embeddium (E -4%, inside the spread).
- Side numbers (not the question, same caveats): with the flag, OptiFine (577) > Embeddium (476-494) > Forge only (461); without it, Embeddium (494) > OptiFine (335) > Forge only (244). Absolute FPS is higher than in T-18 (E0 494 vs 339, V0 244 vs 158) because this session had less load; compare arms within this table only.
- Caveats: one GPU and driver, 2 runs per arm, minimal pack (no 340 mods), one scene; **O arms on Forge 47.2.18 vs E/V on 47.4.28** (the Forge build is a confound for the O-vs-E/V comparisons, not for O1 vs O0, which share it); OptiFine with default settings (no shader pack); the V0-r1 log still printed an "Embeddium" word although the mods folder had only hmc-specifics (no workaround line), probably a config or resource-pack mention. Forge 47.2.18 was installed by the launcher from the Forge maven; OptiFine from optifine.net (7.1 MB, `OptiFine_1.20.1_HD_U_I6.jar`).
- Practical: an OptiFine pack for Forge 1.20.1 needs Forge at or near 47.2.x anyway (newer 47.x crash with I6); add the two JVM arguments to it.
- **Do not read T-19 as "OptiFine + flag beats Embeddium"** (review 2026-12-09). The 577 vs 476-494 gap is not a fair comparison: (1) the scene is entity-heavy at render distance 8, while Embeddium's main gain is terrain/chunk rendering; (2) Embeddium kept the better 1% low (228 vs 150) and OptiFine had 146-212 ms spikes; (3) different Forge builds (47.2.18 vs 47.4.28); (4) minimal pack, no real-mod incompatibilities, which are OptiFine's weak side. Recommendation stays: Embeddium by default; OptiFine only when a pack needs an OptiFine-only feature, and then always with the flag. A fair test (same Forge 47.2.18, real pack, terrain scene at render distance 16+, frame-time spikes measured, about 40-60 min) was offered and declined by the user; open it only if someone asks.
