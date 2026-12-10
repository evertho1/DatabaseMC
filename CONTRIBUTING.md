# Contributing to DatabaseMC

If you make modpacks, run a Minecraft server or write mods, you have probably lost hours to something that is already obvious to you now: two mods that crash together, a "client-only" mod that blocks login, a config line that halves RAM, a host that throttles disk writes. Writing it down here saves the next person those hours.

You do not need to know Git or CSV. Pick the path that fits you.

## Path 1: open an issue (easiest)

[Open an issue](../../issues/new/choose) and pick a form:

| Form | Use it for |
|---|---|
| **Conflict or crash** | two mods that crash, clash, duplicate each other or hide a dependency |
| **Mod fact** | RAM or FPS cost, real side (client/server), a config that helps, a gotcha |
| **Error signature** | a log or crash line that always means the same thing, with its fix |
| **Host notes** | how a server host behaves: panel, SFTP, RCON, startup flags, limits |
| **Correction** | something in the data is wrong or out of date |

Fill in what you know and leave the rest empty. A maintainer turns the issue into a data row and credits you in the commit.

## Path 2: pull request (if you are comfortable with Git)

1. Fork the repo and edit the right file in `data/` (see the [layout](README.md#layout) and [columns](README.md#columns-and-allowed-values)).
2. Keep the format: UTF-8 without BOM, LF line endings, comma separated, quote a field only when it contains a comma, a quote or a line break. Lists inside a field use `;`.
3. Run the checks (CI runs them too):

   ```powershell
   powershell -File scripts\Test-DataCsv.ps1 -Dir data
   python scripts/test_signatures.py
   ```

4. New error signature? Add a short sample log at `tests/fixtures/errors/<signature_id>.log`. It must match its own pattern and no other.
5. Open the PR and fill in the checklist.

## What makes a good entry

- **Versions.** Mod version, Minecraft version and loader. "Crashes with Embeddium" is weak; "Embeddium 0.3.31 + ETF 7.0.2 on Forge 1.20.1" is useful.
- **Evidence and an honest confidence level.** Use `tested` only for what you saw yourself. Use `reported` for a public bug report (link it), `documented` for a mod page or wiki, `verified-in-source` if you read the code, `inferred` if you deduced it. Lower confidence is fine. Overstating it is not.
- **Numbers with context.** RAM and FPS figures need the pack size, heap (`-Xmx`) and how you measured. See [METHOD.md](METHOD.md).
- **One fact per row.** Add a new row instead of rewriting someone else's. If you disagree with a row, open a **Correction** issue with your evidence. Both can stay, each with its source.

## Please do not include

- Server IPs, hostnames, ports, server ids, panel or RCON passwords, API keys.
- Player names, UUIDs, Discord handles, or your client's or server's real name. Use a neutral pack label such as `big-forge-120` or `smp-fabric-121`.
- Text copied from GPL, AGPL or NonCommercial sources. Write the fact in your own words and link the source.

## License

By contributing you agree that data and text go under [CC BY 4.0](LICENSE-DATA) and code under [MIT](LICENSE), the same as the rest of the repo.
