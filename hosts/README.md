# Server hosts

One file per hosting company we have run Minecraft servers on. It covers how to reach each one from a script (API, SFTP, RCON), where the panel hides things, its limits, and the problems we hit. The workflow itself (pull, edit, publish, restart, undo) is kept in private notes. These files hold only per-host facts.

| Host | Panel | Client API from a script | SFTP | SSH key | RCON | JVM flags | Our servers |
|---|---|---|---|---|---|---|---|
| [KineticHost](kinetic-hosting.md) | Kinetic Panel (custom, Pterodactyl-style) | **no**: account not eligible | yes, port 2022 | **yes** (Account → SSH keys) | extra port (Network → Open Port) | yes; heap about 90 % of the plan | modpack server (2026-11) |
| [BisectHosting](bisecthosting.md) | Starbase (built on Pterodactyl) | unverified | yes, port 2022 | unverified | unverified | yes; default heap = whole plan | none yet |
| [Play.hosting](play-hosting.md) | "Game Panel" (custom, Pterodactyl Wings behind it) | **no**: key can be created, but Cloudflare challenges `/api/client` (403) | yes, port 2023 | **yes** (`/account/ssh`) | extra port (Network → Create port, 3 ports on the free plan) | **no**: fixed startup | `smp121` (2026-12) |

## How to read and grow these files

- **Evidence level on every fact:**
  - **verified**: done by us on a real server, with a date;
  - **docs**: the host's official docs, with a link;
  - **reported**: third-party guide or review;
  - **unverified**: not checked yet.
- When something we verified contradicts the docs, keep ours and note the conflict. Example: Kinetic's docs say SSH keys need a ticket, but adding one in the panel worked for us.
- **Never** put passwords, API keys, RCON passwords, panel logins, server ids, node hostnames, addresses or ports here. This repo is public: keep those in private notes.
- On first contact with a new host, copy `_template.md`. Fill it in as you go: where SFTP details are, try the API with a GET, check whether startup flags are editable, and find how extra ports are allocated.

## Problems seen on more than one host

- **Out of inotify instances** on a shared node: boot fails in the first mod that opens a `WatchService` (Cupboard, night-config `FileWatcher`). Retrying Start works. See [`play-hosting.md`](play-hosting.md).
- **Slow disk on autosave:** `Can't keep up` at the autosave interval, then a Watchdog crash in `write0`. See [`../packs/smp121.md`](../packs/smp121.md).
- **Fixed `-Xmx`** = plan RAM − 1 GB is common. About 1 GB stays off-heap for metaspace, threads and the page cache.

## Restart by RCON: the `rconrestart` mod

Our own server-only mod (Fabric 1.21.1 + Fabric API, NeoForge 1.21.1, Forge 1.20.1; clients do not need it). `/restart [seconds] [message]` saves, stops like `/stop` and exits with a non-zero code (default 1), so Wings crash detection starts the server again; `/restart cancel` aborts. Plain `stop` still exits 0.

- Needs crash detection enabled in the panel. Wings does not restart a second crash within ~60 s.
- Whether a plain `stop` restarts depends on the host: Kinetic yes, play.hosting no (see each file).
- Source and jars are local only (not published). Tested 2026-12-08 on clean local servers with a Wings-like wrapper, not yet on a real host.
