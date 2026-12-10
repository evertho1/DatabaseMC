# Diagnosis loop and guard rules

The order of work for a broken or slow pack, and the mistakes it is meant to prevent. The long procedures stay in the `minecraft-modpack` skill; this file holds the short version that anyone (or any agent) can follow.

## Loop

1. **Inventory.** Identify jars by hash, not by file name. Read what the repo already knows (`Get-PackIntel.ps1`).
2. **Classify the symptom** before touching anything: won't start, crash, low FPS (client), high MSPT (server), stutter (GC or disk), network.
3. **Collect evidence.** Full `latest.log` / crash report; for lag, a spark profile taken *during* the lag. Without them the answer is "unknown", not a guess.
4. **Decide** one change, with the reason and how to undo it.
5. **Apply on a copy** (or with a backup). Never open the real world first after removing a mod.
6. **Compare before and after**: same world, same `-Xmx`, same Java, same machine. Revert if worse.
7. **Record** it in `data/cases.csv` and the other tables.

## Guard rules

| # | Rule | Why | Evidence |
|---|---|---|---|
| 1 | Never add up the savings of separate groups. | Shared costs disappear only once. | kitchensink: two halves 2.4 GB, whole group 2.0 GB |
| 2 | Heap differences under ~150 MB are noise; compare only with the same `-Xmx`. | The heap ceiling changes the live figure. | kitchensink: 5,577 MB at 8 GB, 5,337 MB at 7 GB |
| 3 | Lag with a fixed period (autosave, backup) points to disk or host before mods. Check MSPT outside the spikes. | | smp121-autosave |
| 4 | A crash that moves to a different mod on each restart points to the host, not to those mods. | Shared limits (inotify). | smp121-inotify |
| 5 | Process killed by the OS (exit 137, container OOM): **lower** `-Xmx` or leave more native room. Java `OutOfMemoryError: Java heap space`: raise it or cut content. | Opposite fixes. | JVM behaviour |
| 6 | `weight_score` ranks content, it is not a RAM cost. | Misses code-heavy and item-heavy mods. | METHOD.md |
| 7 | Do not remove a mod from one side on a `side_source` of `modrinth` or `jar-hint` alone; check that it registers no items, blocks or packets. | One "optional on client" mod blocked login. | README |
| 8 | Turning a feature off in a config may not stop its work. Measure after. | | kitchensink-dh-hidden-load |
| 9 | Check that the test copy has the same jars as the original. | `[` `]` in file names are PowerShell wildcards. | kitchensink SecurityCraft |
| 10 | One run is not a result for boot time or FPS: repeat, and note what else was running. | ~3 s boot variation; low free RAM depresses FPS. | kitchensink, shaders.csv |
