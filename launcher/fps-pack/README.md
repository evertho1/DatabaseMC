# FPS pack

The list behind the "FPS pack" button of the notalauncher Minecraft launcher: which client-side performance mods it may add to an instance, per loader and game version, and which config files it may create. The rule is **when in doubt, install nothing**. The launcher never removes or updates a mod. It never replaces a config that is already there; it only sets the keys listed in `set`.

`manifest.json`, format 1:

| Field | Meaning |
|---|---|
| `blocked_by_any` | Name markers. If the instance has a mod matching one, nothing is installed |
| `entries[]` | `loaders`, `mc_min` and `mc_max` (inclusive). A loader or version with no entry gets nothing |
| `roles[]` | `name` (shown to the player), `candidates` (Modrinth slugs, most preferred first), `covered_by` (the instance already has a mod that does this job), `blocked_by` (must not be added next to these), optional `after` (only when the pack itself has just installed that slug) |
| `configs[]` | `for` (slug of the mod), `path` (inside the instance, always under `config/`), `file` (relative to the manifest), `sha256`, optional `set` (`key=value` options, `.properties` only, applied when the file already exists) |

A name marker is lowercase letters and digits, matched as a substring of the mod's file name, title, slug or declared name with everything else removed.

## ModernFix dynamic resources

The only config shipped turns on ModernFix's `mixin.perf.dynamic_resources`, which is off by default. It saves RAM (measured: -531 MB of live heap in a Forge 1.20.1 pack, no new missing models) but some mods do not get along with it. It is listed **only for Minecraft 1.20.1** (Forge and Fabric, not Quilt or NeoForge).

- No `config/modernfix-mixins.properties`: the file is created.
- The file is there: only that key is set to `true`, by replacing its value or adding the line at the end. **This turns it on even in a modpack that had set it to `false`**, and again after a player turns it off by hand and installs the pack once more. Every other line, comment and line ending stays as it is.

To stop doing this, remove the `configs` entries from `manifest.json`; the launcher needs no change.

Keep the files with LF line endings: the launcher checks each config against its `sha256`.
