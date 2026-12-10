# KineticHost

- Site: https://www.kinetichosting.com (not kinetichost.com). Panel: **Kinetic Panel**, at `kineticpanel.net`.
- The panel looks like Pterodactyl underneath: SFTP user `<account>.<server id>`, port 2022, Account → SSH keys. The docs do not say it is Pterodactyl. *verified + docs* (https://www.kinetichosting.com/kinetic-panel)
- Docs: https://www.kinetichosting.com/articles/kinetic-panel/

## Access from a script

| What | How | Evidence |
|---|---|---|
| **Client API** | The feature list mentions a "Panel API", but **our account is not eligible for API keys** (the panel said so). Plan requirements: not documented. | verified 2026-11-27 |
| **SFTP** | File Manager → "SFTP" button (top right). Host like `<region>-<x>-<y>-s.kineticpanel.net`, port **2022**, user `<account>.<server id>`. The docs describe only the panel password. | verified + docs ([SFTP](https://www.kinetichosting.com/articles/kinetic-panel/basics/how-to-connect-and-use-sftp)) |
| **SSH key** | **Account settings → SSH keys**: paste the public key. It worked with `BatchMode=yes`. The docs say to open a ticket for key access; the panel field was enough for us. | verified 2026-11-27 (contradicts docs) |
| **RCON** | Network → Network & Ports → **"Open Port"** gives a random extra port. A specific port number needs a dedicated IP and a ticket. | verified 2026-11-28 + docs ([ports](https://www.kinetichosting.com/articles/kinetic-panel/basics/how-to-open-a-port)) |
| **Restart without API** | RCON `save-all flush` then `stop`. The panel's crash detection starts it again in about 25-40 s: Kinetic restarts after a plain `stop` (exit code 0), so no extra mod is needed. Our `rconrestart` mod (`/restart [seconds] [message]`, non-zero exit) is optional here. | verified twice, 2026-11-28 |
| **Startup / JVM** | Settings → General Settings → **Startup flags**: presets and a flag builder, editable. Java version is selectable there (8 to 25, OpenJ9, GraalVM). On an 18 GB Forge 1.20.1 server the effective args were `-Xmx16408M -Xms6563M` plus Aikar. `user_jvm_args.txt` is **not read**: the file does not exist and the server starts. | verified 2026-12-08 (spark, panel) |
| **Panel extras** | Backup Manager under Server Tools (scheduled and lockable backups; count not documented), cron schedules (backups, power, commands), subusers with custom roles, crash notifications. | docs ([backups](https://www.kinetichosting.com/articles/kinetic-panel/basics/how-to-use-the-backup-manager)) |
| **Node location** | Shown in the panel ([how to find it](https://www.kinetichosting.com/articles/kinetic-panel/basics/how-to-find-your-server-id-and-node-location-on-the-kinetic-panel)). Our server is on a `bra-…` node (Brazil). | docs + verified |

## Problems we hit

- Browser automation on this panel was unreliable (sessions dropped, or landed on the login page). SFTP + RCON is the dependable route.
- No API: power actions go through RCON `stop` and the crash detection. If the server does not come back, start it from the panel.

## Our server here

- A Forge 1.20.1 modpack server (2026-11). Connection details are kept privately, not here.
