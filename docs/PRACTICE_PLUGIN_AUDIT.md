# VEXARION Practice Plugin Compatibility Audit

**Audit date:** 2026-12-02  
**Target:** Minecraft Java 26.3 stable / Paper 26.3 / Java 25  
**Status:** Preliminary static review; no plugin installed or executed.

## Executive decision

**Do not select a production Practice plugin yet.** Two free, MIT-licensed candidates advertise 26.3 compatibility, but each has material maturity or verification concerns. The recommended next step is a disposable local test server and a controlled functional test, not a public deployment.

| Candidate | Strengths | Concerns | Decision |
|---|---|---|---|
| [PvP+](https://modrinth.com/plugin/pvp-plus-plugin) | MIT; Paper 26.3 build configuration; duels, parties, queues, kits, arena snapshots and spectating; comparatively small dependency footprint | README requirements are stale (says Paper 1.21.1 / Java 21); stats, fight history, leaderboards, ranked/ELO queues and kit editor are explicitly listed as planned; static code review found an arena snapshot implementation that stores BlockData only, despite README claiming tile-entity/block-state restoration | **First candidate for isolated prototype testing**, only after arena reset issue is resolved or test proves safe |
| [NexPractice](https://modrinth.com/project/K3LSGWqg) | MIT; explicit Paper 1.21.11–26.3 support; duels, queues, parties, tournaments, Crystal kit, stats, leaderboards, multiple arena instances and storage backends | Beta; repository showed only 2 commits at audit time and Modrinth showed low early adoption; requires PacketEvents, PlaceholderAPI and FAWE; more dependencies and integration surface | Keep as **feature-rich alternative**; do not use on a public server before deeper review and testing |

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

1. Use **PvP+ as the first disposable test candidate**, not as an approved production dependency. Its simpler dependency footprint makes the initial test easier to isolate.
2. Treat its arena snapshot/block-entity discrepancy as a blocker. Test chests, signs, containers, banners, item frames and other stateful blocks. Do not use destructible live maps until restoration is proven.
3. Keep NexPractice as a fallback if built-in stats, progression and tournaments become more important than dependency simplicity. Its beta status and required integrations need extra scrutiny.
4. Do not install both together; they overlap in commands, combat lifecycle and arena management.
5. Do not install either on a public network or production host during this audit.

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

