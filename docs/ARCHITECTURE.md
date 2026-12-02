# VEXARION Network — Technical Architecture

**Status:** Proposed architecture; not a deployed service.  
**First gameplay milestone:** Local Practice prototype.  
**Initial compatibility target:** Minecraft Java Edition 26.3, subject to a plugin compatibility audit.

## 1. Architecture decisions

| Area | Initial decision | Reason / gate |
|---|---|---|
| Game edition | Minecraft Java Edition | The first network is designed around Java PvP. |
| Initial game version | 26.3 stable | Current stable release at the time of planning; do not use 26.4 pre-release for production. Re-check before implementation. |
| Runtime | Java 25 for 26.3 | Required by the current Paper documentation. |
| Backend software | Paper | Plugin ecosystem and a straightforward first Practice prototype. |
| First deployment | One local Paper server | Validate combat, kits, arenas and match flow before paying for multi-server infrastructure. |
| Network proxy | Velocity when separate backends are justified | Central routing for Practice, Crystal and later modes. |
| Forwarding | Velocity modern forwarding | Use with supported clients/backends; pair it with network isolation and a secret. |
| Website | GitHub Pages | Existing static public site; separate from game hosting. |
| Source control | GitHub | Keep source, documentation and issue tracking here; never store production secrets. |
| Persistent data | Start with the minimum required by the prototype | Select a database only after statistics, queues and cross-server identity requirements are defined. |

Version and plugin compatibility must be checked together. Minecraft 26.3 is the proposed target, not a promise that every required PvP plugin is ready. If a critical plugin is not compatible, compare a supported stable version against the cost of delaying or replacing that plugin before locking the production version.

## 2. Build stages

### Stage A — Local Practice prototype

Run one Paper server locally. Keep the first prototype deliberately small:
- One spawn/lobby area and a small set of test arenas.
- A limited, documented set of kits.
- Duel creation, countdown, match start, win/loss and arena reset.
- Basic match logs and test statistics.
- No public player accounts, store, paid ranks or public server address.

Use this stage to measure tick performance, memory use, arena reset time and plugin compatibility. A local prototype is for development and testing, not a public always-on service.

### Stage B — Private multi-server test

When separate modes or isolation are genuinely needed, introduce Velocity:
- Velocity is the only public Minecraft entry point.
- Practice and Crystal run as separate Paper backends.
- Backend listeners bind to private interfaces or are firewalled to accept traffic only from the proxy.
- Use a unique modern-forwarding secret, stored outside the repository.
- Test reconnects, proxy/backend restarts, player transfers and failure handling.

### Stage C — Closed beta and public service

Only after the private test is stable:
- Select hosting using measured CPU, memory, storage, network and backup requirements.
- Put the proxy and backends on a private network where possible.
- Add monitoring and tested backup restoration.
- Publish the final rules, privacy notice, support route and moderation/appeal process.
- Publish a public address only after hosting, security and operational checks pass.

## 3. Target network layout

```text
Minecraft Java players
        |
        | TCP public entry point
        v
   Velocity proxy
        |
        | private network only
        +------> Paper Practice
        |
        +------> Paper Crystal (later)
        |
        +------> Paper Events (later)
```

The initial prototype does not need this topology. Do not add a proxy merely for appearance; introduce it when a second backend or a real routing requirement exists.

## 4. Authentication and network security

For a Velocity + Paper deployment:
- Keep authentication enabled at the proxy (`online-mode = true`).
- Configure the Paper backend for proxy forwarding as required by Paper's current documentation; backend offline mode is acceptable only when the backend is not directly reachable by players.
- Set Velocity's forwarding mode to `modern` and configure the matching secret on each backend.
- Restrict backend ports with a host firewall and/or private network. Modern forwarding is not a substitute for a firewall.
- Do not expose backend ports through public firewall rules, shared-host allocations or DNS.
- Keep RCON disabled unless operationally necessary; if enabled, restrict it and use a strong secret.
- Run the server under a dedicated, unprivileged OS account.
- Give staff and plugins only the permissions they need.
- Review plugin source/provenance, permissions, update history and dependencies before installation.
- Keep server software, plugins and the operating system patched; test updates on staging first.
- Store secrets in host environment/configuration outside Git. Never paste them into issues, logs or public support tickets.
- Back up worlds, configuration and required databases; encrypt off-site copies and test restoration.
- Minimise player data collection and define retention, access and deletion procedures.

## 5. Ports and exposure

| Service | Exposure |
|---|---|
| Velocity Minecraft listener | Public TCP entry point; default Minecraft port only if selected at deployment |
| Paper backend listeners | Private interface/private network only; never public |
| RCON | Disabled by default; private/restricted if required |
| Database | Private network only; never public |
| SSH / host administration | Restricted to trusted administrators and secure access methods |

Exact port numbers and firewall rules are deployment-specific and must be documented before opening any ports.

## 6. Hosting and cost policy

- Develop and test locally first; this avoids committing to a paid host before performance needs are known.
- Treat free shared Minecraft hosting as temporary testing only unless its published limits, persistence, availability, networking and security controls meet the project requirements.
- Do not promise 24/7 uptime, DDoS protection, backups or reliable capacity without a provider-backed plan and verification.
- Do not expose a home development machine as the public production network.
- Compare providers only after the prototype produces real resource measurements and expected player concurrency.

## 7. Data and gameplay boundaries

Keep the first milestone focused on the Practice loop. Add shared player identity, cross-server statistics, queues, leaderboards and persistence only when their data model and privacy requirements are defined. Do not publish fabricated player counts, uptime, leaderboards, events or server addresses.

## 8. Release gates

A stage is not complete until its checks pass:

- [ ] Required plugins are verified against the chosen Minecraft/Paper version.
- [ ] Practice match lifecycle and arena reset tests pass.
- [ ] Performance is measured under representative test load.
- [ ] Permissions and staff roles are reviewed.
- [ ] Proxy forwarding is tested with a secret that is not in Git.
- [ ] Direct backend connection attempts are blocked.
- [ ] Backup restoration is tested.
- [ ] Moderation, reporting, appeals and privacy processes are ready.
- [ ] Hosting and operational costs are understood before public launch.

## 9. Official references

- [Paper: Getting started and Java requirements](https://docs.papermc.io/paper/getting-started/)
- [Paper: Velocity player information forwarding](https://docs.papermc.io/velocity/player-information-forwarding/)
- [Velocity: Securing your servers](https://docs.papermc.io/velocity/security/)

This document is an implementation plan. It does not mean that a game server, proxy, database, domain or hosting account has been deployed.
