# VEXARION Practice Plugin Compatibility Audit

**Audit date:** 2026-12-02  
**Target:** Minecraft Java 26.3 stable / Paper 26.3 / Java 25  
**Status:** Preliminary static review; no plugin installed or executed.

## Executive decision

**Do not select a production Practice plugin yet.** Two free, MIT-licensed candidates advertise 26.3 compatibility, but each has material maturity or verification concerns. The recommended next step is a disposable local test server and a controlled functional test, not a public deployment.

| Candidate | Strengths | Concerns | Decision |
|---|---|---|---|
| [PvP+](https://modrinth.com/plugin/pvp-plus-plugin) | MIT; Paper 26.3 build configuration; duels, parties, queues, kits, arena snapshots and spectating; comparatively small dependency footprint | README requirements are stale (says Paper 1.21.1 / Java 21); stats, fight history, leaderboards, ranked/ELO queues and kit editor are explicitly listed as planned; static code review found an arena snapshot implementation that stores BlockData only, despite README claiming tile-entity/block-state restoration | **First candidate for isolated prototype testing**, only after arena reset issue is resolved or test proves safe |
| [NexPractice](https://modrinth.com/project/K3LSGWqg) | MIT; explicit Paper 1.21.11–26.3 support; source includes bounded arena snapshots, instance reservations, copy rollback and startup recovery; queues, duels, parties, tournaments, Crystal kit, stats and leaderboards | Beta; requires PacketEvents, PlaceholderAPI and FAWE; entity copying is disabled in arena schematics; join flow clears player inventory and changes world respawn rules; substantial dependency and integration surface | **Leading candidate for isolated local testing**, after exact dependency compatibility and runtime behaviour are verified; not production-approved |

## Candidate findings

### PvP+

Sources:
- [Modrinth project page](https://modrinth.com/plugin/pvp-plus-plugin)
- [GitHub source](https://github.com/Tutla-Studios/PvP-Plus)
- [Build configuration](https://github.com/Tutla-Studios/PvP-Plus/blob/master/build.gradle)
- [ArenaSnapshot.java](https://github.com/Tutla-Studios/PvP-Plus/blob/master/src/main/java/net/tutla/pvpPlus/arena/ArenaSnapshot.java)
- [plugin.yml](https://github.com/Tutla-Studios/PvP-Plus/blob/master/src/main/resources/plugin.yml)

Positive:
- Modrinth lists Minecraft 26.3 and Paper compatibility, MIT licence and recent updates.
- Build configuration targets Paper API 26.3 and Java 25.
- Core Practice loop is represented: queues, direct duels, parties, kits, arena allocation, rounds and spectating.
- Build file shows no mandatory third-party runtime plugin dependency.

Concerns:
- The README's requirements section still says Minecraft 1.21.1 and Java 21, while the current build configuration targets 26.3 and Java 25. Documentation should be reconciled before deployment.
- The README explicitly lists statistics, fight history, leaderboards, player kit creation, per-kit ranked matching, ELO queues and a kit editor as planned/in progress. Do not assume these exist.
- Static source review of `ArenaSnapshot.java` found that snapshots retain `BlockData` only; block entity/tile data such as chest contents and sign text are not retained, despite comments and README claims suggesting complete block-state restoration. This is a serious arena-integrity issue for maps containing containers, signs or other block entities.
- The plugin descriptor contains a generic permission node for arena/kit/settings administration. Verify every command and subcommand is correctly permission-gated before granting staff roles.
- The repository's current README includes informal/placeholder wording. This is not itself a vulnerability, but it indicates the project needs operational/documentation review.

### NexPractice

Sources:
- [Modrinth project page](https://modrinth.com/project/K3LSGWqg)
- [GitHub source](https://github.com/vqq513/NexPractice)
- [Build configuration](https://github.com/vqq513/NexPractice/blob/main/build.gradle)
- [plugin.yml](https://github.com/vqq513/NexPractice/blob/main/src/main/resources/plugin.yml)

Positive:
- README explicitly declares Paper 1.21.11–26.3 support and Java 25+ for Paper 26.1+.
- Features include queues, duels, party matches, tournaments, Crystal kits, arena copies/resets, player stats and leaderboards.
- MIT licence.
- Build configuration targets Java 21 bytecode while documenting newer Paper support; Paper 26.3 itself must run on Java 25.
- Storage implementations use parameterised SQL statements for values and MongoDB update operations.

Concerns:
- The project identifies itself as beta. Modrinth showed 21 downloads and GitHub showed 2 commits at the time of review; these are maturity signals, not proof of code quality.
- Mandatory dependencies are PacketEvents, PlaceholderAPI and FastAsyncWorldEdit. Each must independently support the exact Paper build and be reviewed/updated.
- The build uses several external Maven repositories and bundles MySQL and MongoDB drivers. Review dependency provenance, versions and update cadence before accepting a release.
- The plugin descriptor documents most admin commands with specific permission nodes, but every command and GUI action still needs a permission test.
- Storage URI/configuration, database authentication, data retention, asynchronous execution and shutdown behaviour require a deeper review before using a remote database.

## Preliminary recommendation

1. Use **NexPractice as the leading disposable local test candidate**, not as an approved production dependency. Its arena manager has substantially stronger safeguards in the reviewed source: bounded snapshot volume, validated IDs, physical-instance reservations, destination backups, rollback paths and startup recovery before matchmaking.
2. Keep the test on a dedicated Practice server/world. NexPractice clears inventory on player join and applies the immediate-respawn gamerule to every loaded world; do not install it into an existing survival network without isolating those side effects.
3. Verify exact PacketEvents, PlaceholderAPI and FastAsyncWorldEdit builds against the chosen Paper 26.3 build. The source uses a BOM-managed FAWE dependency, so record the resolved dependency versions when building.
4. Arena schematics explicitly exclude entities. Test whether VEXARION's intended maps rely on armor stands, item frames or other entity decorations, and plan a separate restoration mechanism if they do.
5. Keep PvP+ as a rejected/blocked alternative until its snapshot, inventory and disconnect issues are fixed. Do not install both plugins together.
6. Do not install either on a public network or production host during this audit.

## Required local acceptance tests

- [ ] Start clean Paper 26.3 on Java 25 and record exact build numbers.
- [ ] Install one candidate in a disposable copy only; verify clean startup and shutdown.
- [ ] Confirm all declared dependencies are from official sources and compatible with the exact Paper build.
- [ ] Verify permission denial for non-staff users on every administrative command and GUI action.
- [ ] Test arena allocation under concurrent duels; ensure one arena cannot be assigned twice.
- [ ] Break/place blocks and modify block entities; verify exact restoration after match, forfeit, disconnect, crash/restart and plugin reload.
- [ ] Verify player inventory, armour, offhand, effects, health, hunger, game mode and location are restored after every match outcome.
- [ ] Test disconnects during queue, countdown, active match, spectator mode and between rounds.
- [ ] Test malformed/oversized kit data and invalid arena configuration.
- [ ] Verify no player can escape arena bounds, spectate private areas or manipulate another match.
- [ ] Test queue matching, party edge cases, duplicate requests and simultaneous joins.
- [ ] Review logs for leaked secrets, excessive personal data and unhandled exceptions.
- [ ] Measure tick time, memory, arena reset duration and performance under representative concurrent matches.
- [ ] Back up and restore worlds and plugin data.

## Scope and limitations

This is a preliminary compatibility and source-sampling review, not a full security audit, penetration test, malware scan or runtime test. A listed Minecraft version is a maintainer compatibility claim; it is not proof that every feature works on every server build. No JAR was downloaded or executed, no server was installed, and no hosting/domain purchase was made.

## Deeper PvP+ source review — 2026-12-02

The following findings were confirmed by reading the current `master` source files, not inferred from the README. Source reviewed: `ArenaSnapshot.java`, `ArenaSerializer.java`, `FightManager.java`, `FightListener.java`, `ArenaCommand.java`, `KitCommand.java`, `CommandSystem.java`, and `plugin.yml`.

### Confirmed blockers and risks

| Severity | Finding | Evidence and impact | Required action |
|---|---|---|---|
| **Critical for destructible/stateful maps** | Arena snapshots do not preserve block-entity state | `ArenaSnapshot.BlockEntry` contains only `BlockData`. Capture reads `block.getBlockData()`; restore calls only `setBlockData(...)`. `ArenaSerializer` persists only `blockData().getAsString()`. Its `addEntry(..., BlockState blockState)` method ignores the supplied `BlockState`. Chest/container inventories, sign text and other tile-state data therefore are not restored by this snapshot path. | Do not use maps with containers, signs or other block entities until fixed and regression-tested. Prefer a complete snapshot format that stores and restores supported `BlockState`/tile-state data as well as `BlockData`. |
| **High if connected to a hub/shared world** | Fight lifecycle clears player inventories without restoring prior contents | `FightManager.setupPlayer` clears inventory before applying the kit. `leaveFight` and `cleanupFight` clear inventory again. The inspected lifecycle does not capture and restore the player's pre-match inventory, armour or offhand. | Run only in a dedicated Practice world/server with no valuable player inventory, or add a tested player-state snapshot/restore system before any shared-hub integration. Test disconnect and crash recovery too. |
| **High — disconnect lifecycle** | Disconnects are handled only while the fight is ACTIVE | `FightListener.onQuit` calls `handleDeath` only when state equals `ACTIVE`. A participant disconnecting during `COUNTDOWN` or `BETWEEN_ROUNDS` is not eliminated by this handler. The inspected code has no corresponding participant cleanup in those states; offline players are skipped during setup, which can leave a team member counted as alive and stall a match. | Handle quit in every non-ended fight state, remove/eliminate the participant safely, resolve the winner if needed, and add reconnect/crash tests. |
| **Medium — permission granularity** | Admin commands share one generic permission node | `plugin.yml` applies `permission.node` (default `op`) to `/arena`, `/kit` and `/pvpsettings`; these commands have no distinct permission nodes per operation. Player-facing `/party`, `/duel`, `/queue`, `/spectate` and `/leavefight` have no explicit descriptor permission, which may be intentional. | Keep the generic admin node restricted to operators. Before staff delegation, introduce granular permissions and test every subcommand and GUI action with non-op accounts. |
| **Medium — input/path hardening** | Arena and kit names are used directly in data-file paths | `ArenaSerializer.fileFor` and `KitSerializer.fileFor` append user-supplied names to files under plugin data folders without visible filename validation in the inspected command path. Admin permission is a mitigating control, but path traversal and invalid filenames should still be rejected. | Restrict names to a short allowlist such as letters, digits, underscore and hyphen; reject separators, dots-only names, reserved names and excessive length. Resolve canonical paths and verify they remain inside the intended data directory. |

### Additional implementation observations

- `FightManager.startFight` marks the supplied arena in use but does not itself reject an arena that is already in use. The arena-selection paths must be checked for race conditions and direct-selection bypasses; add an explicit in-use guard at the fight entry point.
- `ArenaSnapshot.capture` stores a full cuboid in a `HashMap<Location, ...>`. There is no visible volume cap in the reviewed method. Very large admin-defined regions could create memory and tick-time spikes. Add a maximum block count and report estimated capture cost before saving.
- `ArenaSerializer` writes snapshots synchronously to a compressed file. Large arenas may stall the main server thread during save. Measure this on the target PC and consider safe asynchronous file I/O only after Bukkit world/block access has been completed on the main thread.
- The inspected `CommandSystem.execute` runs a matching command but falls through to `return false`; check whether Bukkit consequently treats successful commands as unhandled and emits usage/fallback behaviour.
- The plugin descriptor uses the generic node as the default operator permission for the three administrative command roots. Do not grant `permission.node` to ordinary players.

### Revised decision

**PvP+ remains a no-go for any live or shared-world deployment.** The arena snapshot defect is directly confirmed in both capture/restore and disk serialization. Inventory clearing and disconnect-state handling add further reasons to keep it isolated.

It may still be used for a disposable, empty-inventory local prototype only if the test is explicitly limited to basic duel flow and non-stateful arena blocks. Do not treat a successful duel as acceptance of arena integrity, player-state safety or disconnect handling. No plugin JAR has been downloaded or executed, and no runtime tests have been performed.

### Source references

- [ArenaSnapshot.java](https://github.com/Tutla-Studios/PvP-Plus/blob/master/src/main/java/net/tutla/pvpPlus/arena/ArenaSnapshot.java)
- [ArenaSerializer.java](https://github.com/Tutla-Studios/PvP-Plus/blob/master/src/main/java/net/tutla/pvpPlus/arena/ArenaSerializer.java)
- [FightManager.java](https://github.com/Tutla-Studios/PvP-Plus/blob/master/src/main/java/net/tutla/pvpPlus/fight/FightManager.java)
- [FightListener.java](https://github.com/Tutla-Studios/PvP-Plus/blob/master/src/main/java/net/tutla/pvpPlus/listener/FightListener.java)
- [plugin.yml](https://github.com/Tutla-Studios/PvP-Plus/blob/master/src/main/resources/plugin.yml)
- [ArenaCommand.java](https://github.com/Tutla-Studios/PvP-Plus/blob/master/src/main/java/net/tutla/pvpPlus/commandSystem/command/ArenaCommand.java)
- [KitSerializer.java](https://github.com/Tutla-Studios/PvP-Plus/blob/master/src/main/java/net/tutla/pvpPlus/kit/KitSerializer.java)

## NexPractice deeper source review — 2026-12-02

The current `main` source was reviewed for arena lifecycle, match lifecycle, permissions, dependencies and server-side effects. Files inspected include `ArenaManager.java`, `ArenaData.java`, `QueueManager.java`, `Match.java`, `MatchReportManager.java`, `VpracPlugin.java`, `KitManager.java`, `build.gradle`, `plugin.yml` and the default `config.yml`.

### Positive source-level controls

- **Input validation:** arena and kit IDs use an allowlist of 1–32 letters, digits, underscores and hyphens. This is safer than PvP+'s unchecked names being used in file paths.
- **Arena size cap:** snapshot capture rejects empty/invalid regions and regions larger than 2,000,000 blocks.
- **Instance limits and collision checks:** physical copies are capped at 32; placement checks the world border and horizontal overlap against registered arena instances.
- **Reservation model:** matches reserve a unique physical instance key, not merely the template ID, allowing concurrent matches without selecting the same copy.
- **Copy transaction safeguards:** before creating a copy, the manager persists a pending marker and saves a schematic of the destination's original blocks. Failed copy operations attempt rollback; if rollback fails, the backup is retained and the instance is tracked as disabled rather than silently reused.
- **Startup recovery:** arena instances are restored from their baseline schematic before matchmaking is released. Missing worlds/snapshots are deferred and retried; failed restores leave arenas unavailable rather than silently enabling them.
- **Match disconnect handling:** `QueueManager.handleQuit` removes queue state and routes an active match through the normal forfeit/finish path. The inspected solo match flow checks participant online state during round transitions.
- **Granular admin permissions:** `plugin.yml` defines separate operator-default permissions for kits, arenas, arena menus, lobby, special-item grants, coins, scoreboard administration, tournaments and holograms.
- **Local stats by default:** the shipped configuration uses the local `server` statistics backend. MySQL and MongoDB are optional; do not enable them without setting real credentials and protecting `config.yml`.

### Deployment caveats and unresolved risks

| Severity | Finding | Impact / required action |
|---|---|---|
| **High — isolation required** | The `onJoin` handler clears the player's inventory, armour and offhand, resets game mode and gives Practice lobby items. | This is consistent with a dedicated Practice server, but unsafe on a shared survival server. Treat NexPractice as a standalone game server with no valuable survival inventory. |
| **High — world-wide side effect** | The default `respawn.immediate-respawn` setting is true and is applied as a gamerule to every loaded world. | It affects all players in those worlds, not just NexPractice match participants. Keep the instance dedicated or explicitly assess every world before enabling. |
| **Medium — entity restoration** | Arena snapshot and copy operations call `ForwardExtentCopy.setCopyingEntities(false)`. | Blocks are copied through WorldEdit Sponge schematics, but entities such as armor stands and item frames are not included in those copies. Test map requirements and restore decorative entities separately if needed. |
| **Medium — dependency supply chain** | The plugin hard-depends on PacketEvents, PlaceholderAPI and FastAsyncWorldEdit. The Gradle build uses a FAWE BOM to resolve FAWE modules. | Pin and record exact compatible dependency artifacts for the target Paper build. Review each dependency's provenance, release and security posture; do not use a random rehosted JAR. |
| **Medium — version verification** | The descriptor declares API version 1.21.11 and the build compiles against Paper API 1.21.11 with Java 21 bytecode, while the README claims support through Paper 26.3 and Java 25 runtime. | This may be intentional for forward-compatible bytecode, but only a clean startup and feature test on the exact Paper 26.3 build can establish compatibility. |
| **Medium — operational complexity** | Arena snapshots, physical copies, statistics, tournaments, cosmetics, packet hooks and optional integrations make this a much larger system than PvP+. | More code and dependencies increase the test surface. Start with one arena, one kit, one queue and two test accounts; disable optional integrations until the core works. |
| **Low/Medium — configuration hygiene** | Default MySQL credentials contain placeholder values such as `change-me`; MongoDB URI is unauthenticated localhost. | The default backend is local YAML, so these are not used unless the backend is changed. Never switch to a remote database with the sample values. |

### Revised candidate comparison

NexPractice is now the stronger source-reviewed candidate for VEXARION's longer-term Practice requirements. Its arena management is materially more defensive than PvP+'s simple BlockData snapshot implementation, and its inspected match flow explicitly handles disconnects. However, its feature breadth comes with a larger dependency and operational footprint.

**Current recommendation:** test NexPractice first on the disposable local Paper server, with only required dependencies and optional integrations disabled. Keep the server isolated and use a disposable world. Do not treat source review as proof of runtime safety or Paper 26.3 compatibility.

### Required NexPractice acceptance tests

- [ ] Obtain PacketEvents, PlaceholderAPI and FAWE only from their official release sources; record exact versions and checksums.
- [ ] Confirm the resolved FAWE modules and all transitive dependencies; build from a clean checkout and record the Gradle output.
- [ ] Start on the exact Paper 26.3 build and verify clean enable/disable with no missing API or packet errors.
- [ ] Confirm the default YAML statistics backend works without configuring MySQL or MongoDB.
- [ ] Verify inventory clearing and lobby-item behaviour on join, quit, reconnect, death, forfeit and server restart. Use only disposable test accounts/inventories.
- [ ] Confirm immediate-respawn behaviour is acceptable in every loaded world.
- [ ] Capture and restore chests, shulkers, signs, banners, beds and other block entities; compare contents and block states before and after.
- [ ] Verify entity decorations are intentionally excluded or restored separately.
- [ ] Create multiple copies; confirm no overlap, no shared reservations and safe rollback when a copy operation is interrupted.
- [ ] Interrupt startup recovery and copy operations in a disposable environment; verify backups remain recoverable and unavailable arenas do not enter matchmaking.
- [ ] Disconnect during queue, initial countdown, active combat, round transition, BedFight respawn, spectator mode and tournament registration.
- [ ] Test permission denial for non-op accounts and every staff permission group.
- [ ] Measure memory, tick time and disk use with the local PC's resource limits before increasing arena volume or copy count.

### Scope and limitations

This remains a static source review. No NexPractice JAR or dependency JAR has been downloaded or executed; no Gradle build, malware scan, runtime test, penetration test or Paper 26.3 integration test has been performed. Maintainer compatibility claims are not a substitute for testing the exact release combination.

## Pinned dependency plan for first local test — 2026-12-02

This is a proposed test matrix, not an instruction to download/install while away from the PC. Obtain release JARs only from the linked publisher pages and verify each publisher-provided checksum where available.

| Component | Proposed version | Reason / caveat | Official source |
|---|---:|---|---|
| Paper server | 26.3 stable, exact build + SHA-256 recorded by the existing bootstrap script | The bootstrap queries the Paper Fill API and verifies the JAR checksum. Java 25 runtime is required by the VEXARION bootstrap. | [Paper docs](https://docs.papermc.io/paper/getting-started/) |
| PacketEvents | 2.14.0 | The 23 Sep 2026 release explicitly adds Minecraft 26.3 support; NexPractice pins this exact compile API version. | [Publisher release notes](https://packetevents.com/blog/release-2-14-0/) · [GitHub release](https://github.com/retrooper/packetevents/releases/tag/v2.14.0) |
| PlaceholderAPI | 2.12.3 | NexPractice pins this exact compile API version. Modrinth lists 26.3 compatibility, but the GitHub/Hangar release notes describe 26.2 support and warn that Paper support there was experimental. Treat Paper 26.3 as **needs runtime verification**, not settled solely by metadata. | [Modrinth version](https://modrinth.com/plugin/placeholderapi/version/2.12.3) · [GitHub releases](https://github.com/PlaceholderAPI/PlaceholderAPI/releases) |
| FastAsyncWorldEdit | 2.16.3 Paper build | Publisher's 21 Nov 2026 release and Modrinth version metadata list 26.3 support. Install the Paper-compatible publisher build, not a rehosted JAR. | [Publisher GitHub release](https://github.com/IntellectualSites/FastAsyncWorldEdit/releases/tag/2.16.3) · [Modrinth version](https://modrinth.com/plugin/fastasyncworldedit/version/2.16.3) |

### Build reproducibility issue discovered

NexPractice's `build.gradle` imports `com.intellectualsites.bom:bom-newest:1.56`, then declares FAWE Core and Bukkit compile dependencies without explicit versions. The published BOM 1.56 metadata resolves those modules to FAWE **2.15.0**, while the current publisher release for Paper 26.3 is **2.16.3**. This does not prove the plugin will fail at runtime, but it means the source build is not compiling against the same FAWE release proposed for the server. Before building NexPractice from source, inspect the resolved Gradle dependency graph and either use a BOM that manages 2.16.3 or explicitly pin both FAWE compile modules to a mutually compatible 2.16.3 release. Do not silently assume the BOM's name "newest" means it tracks the latest release.

### Local installation order

1. Paper 26.3 (the existing bootstrap script handles the server JAR and checksum).
2. PacketEvents 2.14.0.
3. FastAsyncWorldEdit 2.16.3 Paper build.
4. PlaceholderAPI 2.12.3.
5. NexPractice JAR built from a clean source checkout after dependency resolution is reconciled.

Start once with only the three required dependencies and NexPractice; do not add FancyHolograms, PlaceholderAPI expansions, MySQL or MongoDB integrations beyond the mandatory PlaceholderAPI plugin itself. The plugin descriptor declares PacketEvents, PlaceholderAPI and FAWE as hard dependencies, so all three must load before NexPractice.

### Acceptance gate

- [ ] Record source URL, version, filename and SHA-256 for every JAR.
- [ ] Inspect Gradle's resolved dependency tree; confirm FAWE Core and Bukkit compile versions match the chosen release.
- [ ] Build NexPractice from a clean checkout with Gradle wrapper; retain build logs and the resulting JAR hash outside the public repository.
- [ ] Confirm each dependency loads cleanly on the exact Paper 26.3 build before installing NexPractice.
- [ ] Confirm NexPractice enables with no linkage errors, missing classes, packet errors or FAWE API errors.
- [ ] Test PlaceholderAPI expansion registration and query the plugin's own expansions; its release metadata conflict means this is an explicit 26.3 compatibility test.
- [ ] Restart twice and verify arena recovery completes before queues/matchmaking are enabled.
- [ ] Keep the server bound to 127.0.0.1; no public ports, no production credentials, no valuable inventories.

## Reproducible CI build prepared — 2026-12-02

A manual GitHub Actions workflow has been added at `.github/workflows/build-nexpractice.yml`.

- It checks out the exact upstream NexPractice source commit `bc88812c66d0244c846622dc3843ee91a0fbde27`, rather than a moving branch.
- It provisions Temurin JDK 21 for compilation. This matches the source's Java toolchain and `options.release = 21`; the eventual Paper 26.3 server still runs on Java 25.
- It provisions Gradle 9.3.0 directly through the official Gradle Actions setup action. This avoids relying on the upstream wrapper JAR, which was not returned by the repository file endpoint.
- It applies a guarded, temporary patch to the checked-out upstream `build.gradle`, explicitly pinning both FAWE compile modules to 2.16.3. It fails if either expected source line is missing or duplicated.
- It runs `dependencyInsight` for both FAWE modules and fails unless the resolved version output contains 2.16.3.
- It runs `gradle clean build`, which also runs the project's configured build checks and Shadow JAR task.
- It uploads the non-plain plugin JAR, dependency-resolution reports, and a metadata file containing the source commit, toolchain versions and artifact SHA-256. The artifact expires after 14 days.
- It is manual-only (`workflow_dispatch`); it does not publish a JAR to the repository, release page or any server.

### Important limits

The workflow file has been committed and fetch-verified, but no workflow run has been started from this chat. Therefore there is no built JAR, build result, dependency resolution log or artifact yet. The build must pass before the JAR can be treated as a test candidate. A successful compile is still not a Paper 26.3 runtime compatibility or security approval.

### How to run it later

In the VEXARION GitHub repository, open **Actions → Build NexPractice test artifact → Run workflow**. Wait for the job to complete. If successful, download the artifact named `nexpractice-1.0.0-paper-26.3-test` from that run and verify the SHA-256 in `build-metadata.txt`. Do not commit the JAR or dependency binaries into the public source repository.

## CI workflow follow-up review — 2026-12-02

The reproducible build workflow was reviewed against the upstream NexPractice Gradle configuration and current GitHub Actions releases.

- NexPractice uses Gradle 9.3.0 in its wrapper properties. The wrapper JAR was not available through the repository file endpoint, so CI provisions Gradle 9.3.0 directly rather than invoking the wrapper.
- The upstream build pins GradleUp Shadow 8.3.10. The CI-only source patch updates this to Shadow 9.6.1, whose published compatibility range includes Gradle 9.2 and later; this avoids pairing the older plugin with Gradle 9.3.0. The original upstream repository is not modified.
- The upstream build's `build` task depends on `shadowJar`, and the task sets the shaded artifact classifier to the empty string. The expected installable output is therefore `build/libs/NexPractice-1.0.0.jar`; the plain JAR has the `plain` classifier.
- CI uses JDK 21 for compilation because upstream sets Java toolchain/release 21. This does not replace Java 25 as the required Paper 26.3 server runtime.
- GitHub Actions references were refreshed to checkout 7.0.1, setup-java 6.2.0 and upload-artifact 7.0.2; Gradle setup-gradle remains on major 6. The build workflow grants only `contents: read`, disables persisted checkout credentials, and uses the basic Gradle cache provider.
- Action references currently use release tags, not full commit-SHA pins. For stronger supply-chain immutability, pin each third-party action to a verified full commit SHA or adopt GitHub's workflow dependency lockfile protection before treating this as production CI.

The CI workflow is still manual-only. No workflow run or artifact has been verified from this chat. The build must pass, and the resulting plugin must still pass the local Paper 26.3 runtime acceptance tests.

## First reproducible NexPractice build — SUCCESS — 2026-12-02

GitHub Actions run **46879933092** completed successfully (workflow run #1, `workflow_dispatch`, commit `afbaabf32ad903328996733eecc7476bb04893ca7ea9f6e051e8eeb179364200`).

All job steps completed successfully:
- Checkout VEXARION instructions and pinned upstream source.
- Set up Temurin JDK 21 and Gradle 9.3.0.
- Apply guarded Shadow 9.6.1 and FAWE 2.16.3 build overrides.
- Resolve FAWE Core and Bukkit to exactly 2.16.3 (both reports show BOM 1.56's 2.15.0 constraint upgraded to 2.16.3).
- Run `gradle clean build`.
- Generate metadata/checksum and upload the artifact.

Artifact:
- Name: `nexpractice-1.0.0-paper-26.3-test`
- Artifact ID: `15600449756`
- Size: 7,166,076 bytes (ZIP)
- GitHub artifact ZIP SHA-256: `1d521d6dd537490bd32d55a59fbf098ad36cbb486fc3e0d7dbd784ccb28758b0`
- Expiry: 2026-12-16 12:21 UTC (14-day retention)
- Plugin JAR: `NexPractice-1.0.0.jar`
- Plugin JAR size: 7,764,504 bytes
- Plugin JAR SHA-256: `ba56eb7aced97b8787ff79f6c54290f3b94b104ee013c8b4cdc078d352a06828`

Downloaded artifact inspection confirmed:
- ZIP integrity passes Python's archive read/CRC checks.
- The JAR contains `plugin.yml`, main class `com.vprac.VpracPlugin`, version `1.0.0`.
- Declared hard dependencies: PacketEvents, PlaceholderAPI, FastAsyncWorldEdit; FancyHolograms is optional.
- Class files include Java 21 bytecode (major 65) and older dependency classes.
- The JAR does not contain nested dependency JARs; required plugins must be installed separately.

This is a successful reproducible **compile/package** result, not a runtime compatibility or malware-clean verdict. No Paper server was started, no plugin was enabled, and no malware scanner or dynamic security test was run. Keep this JAR in quarantine until the isolated Paper 26.3 test and dependency checks pass.

Run: https://github.com/ItsElarumi/vexarion-network/actions/runs/46879933092
Artifact: https://github.com/ItsElarumi/vexarion-network/actions/runs/46879933092

