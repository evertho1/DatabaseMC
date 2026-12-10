# Method

The measuring method (how to rank mods by weight, measure live heap, run bisections, protect the host PC, drive HeadlessMC, time budgets) is kept in private notes, not here. This repo only holds the data. For reference, the topics covered there:

| Topic | Note file |
|---|---|
| Static weight ranking, live heap measurement, same procedure per run, heap ceiling, host RAM, time budget, boot A/B, unused libs | `otimizar-pack.md` |
| HeadlessMC pitfalls (GitHub rate limit, title screens, ConfirmScreen, process rules) | `client-headless.md`, `scripts-e-ambiente.md` |
| Visual benches, first-login screens, `defaultoptions`, shaders | `client-visual.md`, `shaders.md` |
| Integrated-server TPS, thread sampling | `performance.md` (section 11) |

Definitions needed to read the data here:

- `weight_score` = blockstates + item_models. It under-rates item-heavy mods (Silent Gear) and mods whose weight is code or runtime data (Cobblemon, GeckoLib).
- "Live" heap = `jcmd GC.class_histogram` **without** `-all` (forces a full GC). Compare only runs with the same `-Xmx`; differences under ~150 MB are noise. Savings across groups do not add up.
- Each measured value is from a fresh world, measured 1-2.5 min after `joined the game`.
