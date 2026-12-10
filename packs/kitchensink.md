# kitchensink (Forge 1.20.1, 47.4.28)

Big kitchen-sink pack: Cobblemon + tech + magic + adventure + RPG classes, 364 jars originally. Played singleplayer, so the integrated server's load also counts. Test PC: 15.8 GB RAM, RTX 3050.

## Starting state

- It never opened with 4 GB: **OutOfMemoryError** after 16 minutes in GC while loading.
- With 6–8 GB it reached the menu in ~260 s; spawn preparation took 118 s. With 6 GB it ran out of memory after 13 minutes in a world (TACZ gun pre-loading).

## What was disabled first (bulk, before measuring)

- **Lot 1 (20 jars):** Decocraft, TACZ + tacz_npc, structure packs, terrain mods (BOP, TerraBlender, Climate Rivers...), Sinytra Connector + fabric-api + Continuity. Boot went from ~260 s to 179 s and spawn from 118 s to 20 s.
- **Lot 2 (4 jars):** Chipped, Wallpapercraft, Chisel, AllTheCompressed. Live heap dropped ~1.2 GB.

## Live heap per content group (lots 1 + 2 disabled)

Method (see `METHOD.md`): fresh world, `GC.class_histogram`. Raw data: `data/measured-groups-kitchensink.csv`.

Baseline: **5,636 MB live.**

| Group removed | Jars | Live heap | Saving |
|---|---|---|---|
| Magic and adventure | 34 | 3,643 MB | **-1,993 MB** |
| - Apotheosis, Enigmatic Legacy, Silent Gear, Origins, Mahou Tsukai, Reliquary, Tough As Nails, Serene Seasons... | 15 | 4,649 MB | -987 MB |
| - Dimensions and mobs: Twilight Forest, Alex's Caves, Aether, Ice and Fire, Ad Astra, Rats, Vampirism... | 12 | 4,713 MB | -923 MB |
| - Botania, Ars Nouveau, Blood Magic, Occultism, Tinkers' Construct | 7 | 4,939 MB | -697 MB |
| Tech | 45 | 4,406 MB | **-1,230 MB** |
| - IE, AE2, Refined Storage, Industrial Foregoing, Draconic, Cyclic, ExU Reborn | 9 | 5,070 MB | -566 MB |
| - Create, Mekanism | 7 | 5,212 MB | -424 MB |
| Deco and food | 30 | 4,587 MB | **-1,049 MB** |
| - Bibliocraft, Quark, Macaw's, MrCrayfish/Refurbished furniture, Supplementaries, SecurityCraft | 15 | 4,839 MB | -797 MB |
| RPG and weapons (measured with magic already removed) | 34 | 3,105 MB | ~-540 MB |

## Conclusions

- After Decocraft and Chipped, **no single mod dominates**. Weight follows the amount of content (items, blocks, recipes, models), spread over dozens of mods.
- Savings do not add up: removing the two magic halves separately saves 2.4 GB, removing the whole group saves 2.0 GB.
- The protected core is about **2 GB** of live heap: Cobblemon + addons, libraries, performance and QoL mods.
- Allocation is roughly **live + 1.5 GB (peak) + 1 GB margin**. For a 5 GB allocation, live heap must be around 2.5–3 GB. Even without magic + RPG (68 jars), live was 3.1 GB.

## Per-mod estimates (not measured)

These come from each subgroup's measured saving, split by `weight_score`. Use them for ranking only:

Silent Gear ~300, Botania ~250, Create ~230, Twilight Forest ~210, Tinkers ~180, Spartan Weaponry ~170, Bibliocraft ~165, Alex's Caves ~150, Immersive Engineering ~140, Enigmatic Legacy ~125, Quark ~125, Ad Astra ~120, Aether ~120, Mahou Tsukai ~115, Ice and Fire ~110, Blood Magic ~105, Refined Storage ~105, Mekanism ~100, Ars Nouveau ~100 MB.

## Measured later (phases 3-5, December 2026)

- ModernFix `mixin.perf.dynamic_resources=true`: live heap 5337 -> 4806 MB (-531 MB) and boot -32 s, no new missing models. Per-mod detail in `data/mod-notes.csv`.
- Heap ceiling effect on "live": 5577 MB with `-Xmx8G` against 5337 MB with 7 GB for the same mod set; two runs with the same ceiling differed by ~60 MB (noise below ~150 MB).
- Nine RAM runs took about 2 hours (8-10 min each: boot 2.5-3 min, world creation ~2 min, measurement ~1.5 min). Two histogram reads 30 s apart agreed within 1 MB in all runs.
- Removing smoothboot + preloading-tricks: boot -8 s (142.8/145.9 s with, 136.0/137.5 s without; ~3 s variation between identical boots).
- Integrated-server TPS (4 game runs, ~1 h): TPS 20, median 13-19 ms/tick, 95th percentile under 45 ms flying ~10 blocks/s over BOP + structure mods. Nothing removed for TPS; Chunky pre-generation not needed.
- Unused-lib scan (364 jars, ~50 s): agreed with the 4 manual findings and found inzhefopcore, mezz_config and Sodium Options API. Re-Avaritia's Rhino `Context` reference is harmless.
- The `[1.20.1] SecurityCraft v1.10.2.1.jar` file name (`[`/`]` are wildcards) was skipped by the instance-to-test-copy sync in every run; comparisons stay valid, absolute numbers a little low.
- First-login screens that covered the world during visual benches: MCA `DestinyScreen`, Origins `ChooseOriginScreen` (the first before/after pair measured that menu at ~90 FPS).
- Visual copy: a 6 GB heap showed 8-8.7 GB in Windows; other desktop apps were open and ~9.6 GB was free.

## Heap retainers at the main menu (2026-12-08, Eclipse MAT, headless, live 2573 MB)
Retained MB: jar file systems (`jdk.nio.zipfs`) 499, BlockState 265, TaCZ 175, Cobblemon+MoLang 153, ModernFix 137, Mixin+ASM 137, baked/resource models 136, GeckoLib+mclib 80, playerAnimator 62. Sets can overlap. Details: `docs/test-plan.md`, T-11.

## Not tested yet

- Re-enabling the lots one at a time.
- FPS: Distant Horizons radius, Embeddium settings (DH 3.3.3 later re-added with an FPS config).

## Final FPS (2026-12-03, all phase-6 mods, RTX 3050 laptop, 1280x720, RD 10, two 15 s benches)
| Shader | Avg FPS | 1% low |
|---|---|---|
| none | 147-178 | 45-49 |
| MakeUp-UltraFast 9.6a | 76-101 | 27-35 |
| Complementary Unbound r5.10 | 67-77 | 29-39 |

Test PC had under 1 GB free RAM (Java of the 6 GB visual copy used 8-8.7 GB in Windows), so absolute numbers are low. Local AtlasGuard jar needed a pack.mcmeta: without one, Forge's warning screen blocked Quick Play.

## Client world lag (singleplayer)

- The internal server ran at ~86 ms/tick, split among Pehkui, Origins, TAN and Cobblemon (entity ticking, CPU-bound with GPU ~40%). `simulationDistance` was lowered 6 -> 5.

## Estado final 2026-12-05

- JEI replaced by EMI + TooManyRecipeViewers (tmrvfix jars for Polymorph and Tinkers Construct); DH 3.3.3 back with an FPS-oriented config; 8 unused libs disabled; client mods added.
