# Initial Technical Architecture

## Prototype
Start with one local Paper server and separate arenas/mode configurations. This keeps the first prototype simple and avoids paying for multi-server infrastructure before gameplay is validated.

## Later network layout
A Velocity proxy can route players to separate Paper backends such as Practice and Crystal. When that stage arrives:
- Enable modern forwarding with a strong secret.
- Restrict backend ports so only the proxy can reach them.
- Keep backend servers inaccessible directly from the public internet.
- Back up worlds, configs and databases.
- Keep credentials outside Git.

## Suggested components
- Paper: Minecraft Java server implementation
- Velocity: proxy for multi-server routing
- GitHub: source control and issue tracking
- GitHub Pages: static public website
- PostgreSQL or MariaDB: later persistent player data, if needed

Do not deploy a proxy architecture until there is a real need for separate backends.
