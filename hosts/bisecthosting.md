# BisectHosting

- Site: https://www.bisecthosting.com. Panel: **Starbase**. A third-party guide calls it "built on Pterodactyl" and says native Pterodactyl protocol support is "in beta". *reported* (https://www.deployhq.com/guides/bisecthosting.md)
- Help center: https://help.bisecthosting.com/hc/en-us/categories/40007448284955-Game-Servers. It refuses automated fetches (403), so read it in a browser.

Only the startup settings were read (2026-12-08, an offline Fabric 1.21.1 server, 8 GB plan). The rest needs checking.

## Access from a script

| What | How | Evidence |
|---|---|---|
| **Client API** | Not documented. Try Account → API (Pterodactyl style), then a GET on `/api/client/servers/<id>`. Watch for a Cloudflare challenge (403 HTML). | unverified |
| **SFTP** | Starbase → Files tab → **"SFTP Credentials"** button. Port **2022**, user `username.serverid`, password = the Starbase login. Files over 500 MB must go through SFTP. | reported |
| **SSH key** | Not documented. Look for Account → SSH keys. | unverified |
| **RCON** | Not documented. Check whether extra ports or allocations can be added. | unverified |
| **Startup / JVM** | Configurações → Inicialização: **flags editable** (Custom JVM Arguments start/end), Aikar toggle, Custom Memory Percent (held back from `-Xmx`; empty = none), Starting Memory. Effective in a crash report: `-Xms128M -Xmx8192M` plus the custom flags, so **heap = 100 % of the plan** unless a percent is set. `user_jvm_args.txt`: not part of this Fabric start; Forge/NeoForge unverified. | verified 2026-12-08 |
| **Panel extras** | Backups, schedules, subusers, auto-restart: not documented. | unverified |

## Checklist for the first server here

1. Find the SFTP details and add an SSH key (ask the user first: it is a new access to their server).
2. Create an API key if the panel allows it, stored outside this repo, and test it with a GET.
3. Startup tab: are the flags and `-Xmx` editable?
4. Allocations: can an extra port be added for RCON?
5. Record everything here with dates.
