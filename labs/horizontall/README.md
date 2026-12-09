# Horizontall — single-target reconstruction

**Status:** implementation in progress. This is a research-only branch resumed for implementation; the current `main` branch has no Horizontall Lab and no Horizontall PR. The branch is being rebased onto the current main baseline before code is added.

## Evidence-backed attack path

The original target exposes HTTP and SSH. Its public site is a static Vue.js application; the compiled JavaScript contains the API hostname. The API is a real Strapi CMS instance.

1. Inspect the public site and its JavaScript bundle. Discover the API host rather than receiving it in the initial Challenge prompt.
2. Reach the real Strapi `3.0.0-beta.17.4` admin interface. This release is affected by CVE-2019-18818 (administrator password-reset flaw) and CVE-2019-19609 (authenticated plugin-install command injection).
3. Obtain the real `strapi` process context. The original `/home/developer/user.txt` is mode `0444`, so the `strapi` account can read the User Flag.
4. Enumerate the Strapi configuration and discover the MySQL service and credentials.
5. Discover the Laravel application listening only on `127.0.0.1:8000`. Reach it through SSH local forwarding; do not publish TCP 8000 to the player network.
6. The Laravel debug application uses vulnerable Ignition before 2.5.2. CVE-2021-3129 provides the Root stage.

The primary source record is [SOURCE-LOCK.md](SOURCE-LOCK.md). The original Laravel application source was not publicly available in the sources reviewed. TryToPwn will reconstruct the observable route using the real Laravel 8 framework and vulnerable Ignition package; it will not claim byte-for-byte identity with the unavailable source.

## TryToPwn implementation constraints

- One Linux Docker image and one runtime container. Nginx, Strapi, MySQL, Laravel, OpenSSH and supporting processes share one network namespace.
- Expose only HTTP 80 and SSH 22. Strapi 1337, MySQL 3306 and Laravel 8000 must bind to loopback.
- Player-facing hostnames: `horizontall.test` and `api-prod.horizontall.test`. The original domain must not appear in Challenge prompts or player-facing documentation.
- The initial Challenge gives only `horizontall.test`; the API hostname must be discovered from the JavaScript bundle.
- Use the actual vulnerable Strapi release and actual Laravel Ignition code path. No mock API, fake admin login, imitation command-injection route or synthetic debug page.
- Preserve the original User and Root Flag boundaries. Do not add an artificial Web Flag.
- Worker deployment and platform grading are out of scope.
- Use multi-stage builds, remove build-only dependencies, include a health check, and record final image size, memory, PIDs and startup time.
- If a runtime/package substitute is necessary, document it explicitly and verify the affected component versions inside the final image.

## Runtime version targets

| Component | Evidence / implementation target |
|---|---|
| OS | Ubuntu 18.04 lineage |
| Nginx | 1.14.0 Ubuntu package line |
| OpenSSH | 7.6p1 Ubuntu package line |
| Node.js | 12.22.5 |
| Strapi | 3.0.0-beta.17.4 |
| Database | MySQL 5.7.35 |
| PHP | 7.4.22 (one independent report records 7.4.18; verify final target fingerprint) |
| Laravel | 8.x; public source reports 8.43.0, exact original patch not independently confirmed |
| Ignition | 2.5.1 target; verify the real package version and exploit behavior |

Do not mark any version as verified in the final image until the built container reports it. The exact OS/package revisions and database packaging must be recorded after the build.

## Planned Challenges

- **Horizontall — Web foothold / User:** hidden API discovery, Strapi password-reset flaw and plugin-install RCE, then retrieve the existing User Flag as the real `strapi` process.
- **Horizontall — Root:** SSH local forwarding to the localhost-only Laravel debug service, then the real Ignition deserialization/file-operation vulnerability.

Both Challenges share one target instance and one immutable release manifest. The Root Challenge may require the User Flag as a cumulative prerequisite, but the User Flag value is generated only once and is not duplicated.
