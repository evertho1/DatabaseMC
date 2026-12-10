# Play.hosting

- Site: https://play.hosting. Panel: https://panel.play.hosting (their own UI, called "Game Panel").
- The servers run on Pterodactyl Wings: node names look like `play-<region>-<x>-<n>.wings.play.hosting`, and files are owned by `pterodactyl`. The panel itself is not stock Pterodactyl. *verified 2026-12-06*
- Docs: https://help.play.hosting (8 pages: introduction, hardware, setup, queue, console, upload, crossplay, voice chat). No API, SFTP or RCON docs. *docs*

## Plans and hardware

- **Free plan:** 3 GB RAM, 10 GB NVMe, no slot limit. Free servers wait in a start queue of seconds to minutes. Stopped servers move to HDD storage; running ones are on NVMe. *docs* (https://play.hosting, https://help.play.hosting/minecraft/queue.md, https://help.play.hosting/hardware.md)
- **CPU:** the docs say Ryzen 7950X. Our server's `hs_err` showed an **AMD Ryzen 9 9950X, 32 cores**, of which our container gets 2 (200%). *verified 2026-11-25*
- **Free-plan nodes:** Brighton (UK), New York, Amsterdam, Los Angeles. *docs*
- **"Limbo":** an idle server with no players gets a banner "Your server is about to enter limbo" with a countdown and a "Pause now" button, then it is paused. *verified 2026-12-06*

## Access from a script

| What | How | Evidence |
|---|---|---|
| **Client API** | Account → API keys creates a `ptlc_` key. But every script call to `https://panel.play.hosting/api/client/...` gets Cloudflare's managed challenge (403, HTML "Just a moment…"). **Unusable from scripts. Do not try to get around the challenge.** | verified 2026-12-06 |
| **SFTP** | Files tab → **"SFTP details"** button (not under Settings). Host `play-<region>-<x>-<n>.wings.play.hosting`, **port 2023**, user `<account>.<8-char server id>`. | verified |
| **SSH key** | Account → **SSH keys** (`/account/ssh`): name + public key → "Add SSH key". Works for SFTP with `BatchMode=yes`. Otherwise the password is the panel login. | verified |
| **SFTP quirks** | `ls -l .` masks permissions (`-rw-******`) and prefixes `./`. `ls -l <dir>` shows full permissions. The link count is `?`. | verified |
| **RCON** | Network → **Create port**: up to 3 ports on our plan. The new port comes with its own IP , not the game hostname. Set `enable-rcon=true`, `rcon.port=<port>` and a password in `server.properties`, then restart. Logs `RCON running on 0.0.0.0:<port>`. | verified 2026-12-06 |
| **Console** | Console tab, input "Type a command without the /". Usable through browser automation: `say …`, `spark …`. | verified |
| **Power** | Start / Restart / Stop buttons in the header. Restart through browser automation worked. | verified |
| **Restart without API** | A plain RCON `stop` exits with code 0 and **the server stays off**: someone has to press Start. To restart by RCON, install our server-only `rconrestart` mod and run `/restart [seconds] [message]` (clean save, then a non-zero exit code that the crash detection picks up). A second crash within ~60 s is not restarted. Installed and loaded on 2026-12-09 (`help restart` answers); `/restart` itself not yet run on the host. | `stop`: our experience; `/restart`: local test |
| **Startup / JVM** | Settings → Startup shows a **fixed** command: `java -Xms128M -Xmx$((RAM-1024))M -Dterminal.jline=false -Dterminal.ansi=true -jar server.jar`. **No field for JVM flags.** Only the jar name and the Java version (Java 21 selected) can change. **2026-12-08 (spark):** flags not editable, `user_jvm_args.txt` not read (`-jar` start), effective `-Xmx2048M -Xms128M` on the 3 GB plan; the live args also carry `-XX:-UseBASE64Intrinsics`. | verified |
| **Panel extras** | Settings → General: auto-restart on crash (on), kill if shutdown fails, shutdown timeout 60 s. Home shows "Recent crashes" (crash, failed to start) with times. Backups, Subusers, Players, Modpacks and Marketplace are in the sidebar. | verified |

## Problems we hit

- **Autosave stalls from slow disk writes** (2026-12-06):
  - Every full save froze the server 3-36 s, and one passed 60 s, so the Watchdog crashed it.
  - spark: 84% of slow-tick time was in `write0` writing tiny `world/data` files.
  - Details and the mitigation: [`../packs/smp121.md`](../packs/smp121.md).
  - Still to do: ask support about the node's disk.
  - 2026-12-09: one save froze 164 s writing 191 files of 758 KB in total (about 1 s per file). Vanilla 1.21.1 opens each `.dat` with `SYNC`; details in the pack file.
- **Boot fails when the node runs out of inotify instances** (2026-12-06):
  - The panel says "Your server has too many files or connections open".
  - The crash lands in whichever mod opens a `WatchService` first (Cupboard 4.2, then Blackgear Platform's night-config).
  - It started on the 5th Start, about 4 min later. Probably also the "Failed to start" 8 days earlier.
  - The panel's auto-restart gives up after 2 crashes within 60 s ("Aborting automatic restart").
- **Java 25 + spark async-profiler** crashed the JVM (SIGSEGV) and left a 1 GB `core.1` in the server root. Use `spark profiler start --force-java-sampler` (spark has no `--engine` flag: `--engine java` is ignored and the async engine runs; verified 2026-12-08, spark 1.10.109).

## Our server here

- `smp121`: Fabric 1.21.1, 3 GB free plan, New York node.
- Write-up: [`../packs/smp121.md`](../packs/smp121.md).
