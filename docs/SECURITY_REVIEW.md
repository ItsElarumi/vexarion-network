# VEXARION Repository Security Review

**Review date:** 2026-12-02  
**Repository:** `ItsElarumi/vexarion-network`  
**Branch reviewed:** `main`  
**Review type:** Configuration and repository hygiene review; not a penetration test or full security audit.

## Executive summary

The repository has a sensible baseline for an early-stage public project: the NexPractice build workflow is manual-only, grants read-only repository content permission, checks out upstream source at an exact commit, disables persisted checkout credentials, and uploads a short-lived test artifact rather than committing the JAR. Dependabot is configured for weekly GitHub Actions updates, and the security policy clearly states that no live game server or player-account service exists.

Two hardening changes were made during this review:

1. Added ignore rules for common private-key, keystore, credential and local backup file extensions.
2. Reduced the GitHub Pages workflow permissions from workflow-wide deployment permissions to job-specific permissions: the build job gets `contents: read` and `pages: read`; the deploy job gets `pages: write` and `id-token: write`.

The remaining main supply-chain issue is that third-party Actions are referenced by mutable release tags rather than verified full commit SHAs. Repository-level GitHub security settings and branch protection could not be confirmed through the available repository connector, so they are marked **unverified**, not disabled.

## Findings

| Priority | Area | Finding | Recommendation / status |
|---|---|---|---|
| Medium | Actions supply chain | Workflow steps use version tags such as `actions/checkout@v7.0.1`, `actions/setup-java@v6.2.0`, `actions/upload-artifact@v7.0.2`, `gradle/actions/setup-gradle@v6`, and Pages action tags. Tags are easier to move than immutable commit references. | **Open.** Resolve each release tag to its verified full commit SHA, pin to that SHA, and retain the human-readable version in a comment. Configure Dependabot to update the SHA pins. |
| Low / improved | Pages token scope | Previously, the Pages workflow granted `pages: write` and `id-token: write` to both jobs, although only deployment needs those permissions. | **Fixed.** Build job now has `contents: read` and `pages: read`; deploy job alone has `pages: write` and `id-token: write`. Re-run Pages deployment to verify the permission change. |
| Low / improved | Secret-file hygiene | Original ignore rules covered environment files and common database/JAR outputs but not common private-key and keystore formats. | **Fixed.** Added ignores for `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `*.secret`, and local backup/dump extensions. Ignore rules do not remove files already tracked and are not a substitute for secret scanning. |
| Low | Build workflow | NexPractice build is manual-only, grants `contents: read`, uses `persist-credentials: false` for both checkouts, pins the upstream source commit, and does not publish a release or deploy to a server. | **Good baseline.** Keep it manual-only until the plugin has passed local runtime tests. |
| Informational | Artifact exposure | The test JAR is uploaded as a GitHub Actions artifact in a public repository, with 14-day retention. It is not committed to Git, but should not be treated as confidential. | **Open awareness item.** Assume anyone with public repository read access may be able to obtain the artifact. Do not place secrets, private configuration, or private player data in it. |
| Unverified | Secret scanning / push protection | Repository settings could not be read through the available connector. Code-search probes for common token/private-key markers returned no indexed matches, but this is not a complete scan of every Git object or historical commit. | **Needs owner verification.** Enable secret scanning and push protection if available; review alerts and scan repository history. |
| Unverified | Branch protection / rulesets | The connector did not expose the `main` branch protection or ruleset configuration. | **Needs owner verification.** At minimum, block force pushes and branch deletion. Consider pull-request review and required checks once suitable automated checks exist. |
| Unverified | Code scanning | No CodeQL workflow was found among the two workflow files inspected, and repository security settings were not accessible. | **Recommended.** Consider CodeQL or another code-scanning workflow for scripts and future plugin code. |
| Low | CI coverage | The NexPractice workflow performs a reproducible build and dependency-resolution checks, but does not yet run runtime integration or security tests. | **Open by design.** Add tests only when they can be run reliably; local Paper 26.3 acceptance tests remain mandatory. |

## Checks performed

- Confirmed repository metadata: public visibility, default branch `main`, not archived.
- Inspected `.github/workflows/build-nexpractice.yml` and `.github/workflows/pages.yml`.
- Inspected `.github/dependabot.yml`, `SECURITY.md`, `.gitignore`, `README.md`, and the Practice audit/setup documentation.
- Confirmed Dependabot is configured for weekly GitHub Actions dependency updates, with a five-PR limit.
- Reviewed the NexPractice workflow's permission scope, manual trigger, source commit pin, credential persistence settings, Gradle setup, dependency pinning and artifact retention.
- Ran indexed code-search probes for common private-key and token markers (`BEGIN PRIVATE KEY`, `ghp_`, `xoxb-`, `CLOUDFLARE_API_TOKEN`, `ADMIN_TOKEN`, and generic password/token assignments); no indexed matches were returned.

## Limitations

- This review did not inspect every historical Git object, every file blob, GitHub Actions logs, repository secrets, environment secrets, collaborator access, or external account settings.
- GitHub code search returning no matches is not proof that no secret exists.
- Branch protection, rulesets, secret scanning, push protection, Dependabot alerts and CodeQL status remain unverified because the connector did not expose those settings.
- No malware scanner, dynamic analysis, penetration test or Paper runtime test was performed.
- The NexPractice artifact is a compile/package output only and is not approved for production.

## Next actions

1. Pin all third-party Actions to verified full commit SHAs and configure Dependabot to maintain them.
2. Open GitHub repository **Settings → Security → Code security** and verify secret scanning, push protection and Dependabot alerts.
3. Open **Settings → Rules → Rulesets** (or branch protection settings) and protect `main` against force pushes and deletion.
4. Re-run the GitHub Pages deployment after the permission-scope change.
5. Keep the NexPractice artifact out of production until the isolated Paper 26.3 runtime acceptance tests pass.

