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

Do not copy a plugin into `plugins\\` yet. **NexPractice is the leading candidate for a disposable local test**, not a production-approved plugin. Its source audit found useful arena-copy safeguards, input validation, recovery handling and queue quit handling, but Paper 26.3 compatibility still needs a clean build and real runtime tests.

The first manual GitHub Actions build succeeded: [run 46879933092](https://github.com/ItsElarumi/vexarion-network/actions/runs/46879933092). It pins the upstream source commit and explicitly pins the FAWE compile dependencies. The uploaded artifact is [nexpractice-1.0.0-paper-26.3-test](https://github.com/ItsElarumi/vexarion-network/actions/runs/46879933092), retained until 2026-12-16. The JAR SHA-256 is recorded in the [Practice audit](https://github.com/ItsElarumi/vexarion-network/blob/main/docs/PRACTICE_PLUGIN_AUDIT.md). This is a successful compile/package only: it has not been enabled on Paper 26.3, dynamically tested or malware-scanned. Do not install it on a shared world or production server.

PvP+ is **not approved for live/shared-world use** because its reviewed arena snapshot path does not preserve block-entity state and its match lifecycle has additional concerns. Do not use it as the first candidate.

Even after a successful build, install NexPractice only on this standalone Practice test server, with its required dependencies. Test dependency loading, arena restore, inventories, reconnects, restarts and PlaceholderAPI behaviour before considering any wider use. Never test it on a valuable world.

Audit: [Practice plugin source and dependency audit](https://github.com/ItsElarumi/vexarion-network/blob/main/docs/PRACTICE_PLUGIN_AUDIT.md)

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
