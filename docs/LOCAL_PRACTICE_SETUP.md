# Local Practice Prototype — Windows 10

**Status:** Bootstrap prepared; not run on the developer's PC.  
**Target:** Paper 26.3 stable, Java 25, local-only.  
**Server path:** `%USERPROFILE%\VEXARION-DEV\practice-26.3`

## Why local-only

The development PC has limited memory. This setup caps the Java heap at 2 GB, limits view and simulation distance, and binds the server to `127.0.0.1`. It is intended for one local Minecraft client and short test sessions, not public hosting or multiplayer over the internet.

## 1. Install Java 25

Install a trusted Java 25 runtime (JDK or JRE) from a reputable vendor. Use the official Paper requirements page to confirm the current requirement:
https://docs.papermc.io/paper/getting-started/

Close and reopen PowerShell, then check:

```powershell
java -version
```

The first line should identify Java 25.

## 2. Get the bootstrap script

Run the repository script from PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\dev\practice\setup-local-paper.ps1
```

The script:
- Queries PaperMC's official downloads API for the latest stable 26.3 build.
- Downloads Paper into your user-profile development directory.
- Verifies the downloaded JAR against PaperMC's published SHA-256.
- Creates a local-only server configuration and a 2 GB startup script.
- Leaves `eula=false`.
- Does not install plugins, accept the EULA, open firewall ports, or start the server.

If the script says Java is missing or not version 25, stop and fix Java first. It deliberately refuses to continue with an unexpected runtime.

## 3. Review the EULA and start

Open:

`%USERPROFILE%\VEXARION-DEV\practice-26.3\README-FIRST.txt`

Read the Minecraft EULA at https://www.minecraft.net/eula. If you agree to it, edit the local `eula.txt` and change `eula=false` to `eula=true`. This is an explicit user decision; the bootstrap does not make it for you.

Then run `start.bat`. Stop the server using `stop` in its console.

In Minecraft Java on the same PC, connect to:

`127.0.0.1`

## 4. Plugin installation is a separate gate

Do not copy a plugin into `plugins\` yet. PvP+ is only a candidate. The preliminary source review found an arena snapshot implementation that stores block data without preserving block-entity contents. First obtain the exact 26.3 plugin release from its official Modrinth page, verify its file hash and inspect/fix the arena restoration behaviour. Never test it on a valuable world.

Official candidate page: https://modrinth.com/plugin/pvp-plus-plugin

## 5. Safety and cleanup

- Keep `server-ip=127.0.0.1` and `online-mode=true`.
- Keep the whitelist enabled.
- Do not create router port forwards or firewall exceptions.
- Do not expose RCON.
- Do not use real player data or production credentials.
- Back up any test world you want to retain.
- The server directory is outside Git and can be deleted independently when no longer needed.

## 6. Acceptance checklist

- [ ] Java 25 detected.
- [ ] Paper download checksum verified.
- [ ] EULA reviewed and accepted by the user before startup.
- [ ] Server starts without errors and reports Paper 26.3.
- [ ] Local client connects using `127.0.0.1`.
- [ ] A second attempt from another device cannot connect (expected).
- [ ] Server stops cleanly and restarts with the test world intact.
- [ ] Plugin candidate reviewed before installation.

## Official references

- Paper requirements and startup: https://docs.papermc.io/paper/getting-started/
- Paper downloads API: https://docs.papermc.io/misc/downloads-service/
- Minecraft EULA: https://www.minecraft.net/eula

**This guide and script prepare a local test environment only. They do not mean a server has been installed or started on the user's computer.**
