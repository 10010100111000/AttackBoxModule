# Horizontall source lock and evidence

## Original machine evidence

- Reference machine: Horizontall, Linux / Easy, released 2021-08-28.
- Original public ports: TCP 22 (OpenSSH 7.6p1 Ubuntu 4ubuntu0.5) and TCP 80 (Nginx 1.14.0 Ubuntu).
- Original site is a static Vue.js application. The compiled JavaScript reveals the API virtual host.
- Original internal listeners include Strapi 127.0.0.1:1337, MySQL 127.0.0.1:3306 and Laravel 127.0.0.1:8000.
- Original Strapi process account is UID 1001 with home `/opt/strapi`; its application directory is `/opt/strapi/myapi`.
- Original developer account is UID 1000. It is not the SSH foothold used by the intended path.

## Strapi and the Web foothold

- Strapi: `3.0.0-beta.17.4`.
- Node.js: `12.22.5`.
- The first runtime test exposed a modern `tough-cookie` transitive package using optional chaining unsupported by Node 12. The reconstruction pins the legacy Purest / Request / Tough Cookie path and asserts the version resolved by the nested Request module.
- Original database connector: `strapi-hook-bookshelf` using MySQL.
- Original MySQL server: `5.7.35-0ubuntu0.18.04.1`.
- Original database: `strapi`, bound to loopback TCP 3306.
- Original Strapi listener: loopback TCP 1337, reverse-proxied by Nginx for the API virtual host.
- The public API exposes `/reviews`, while `/users` is forbidden.
- The application bootstrap idempotently enables only `application.review.find` and `application.review.findone` for the `public` users-permissions role. It does not enable any user-controller actions or review writes.
- Review routes are mounted at `/reviews` and `/reviews/:id`. Do not use a root `/:id` route: it shadows unrelated single-segment paths such as `/users` and the intended public collection URL.
- The original API version is discoverable from `/admin/init`.

### CVE-2019-18818 — unauthenticated administrator password reset

- Affected Strapi versions: before `3.0.0-beta.17.5`.
- Root cause: the admin password-reset controller passes the caller-supplied `code` value directly into the Bookshelf query for `resetPasswordToken`.
- The upstream fix stringifies the code before querying: https://github.com/strapi/strapi/pull/4443
- The Lab bootstrap creates the administrator without assigning a recovery token. Do not seed a predictable token such as `1`; that would turn the intended vulnerability into a guessable reset code and bypass the actual bug.
- Advisory: https://github.com/advisories/GHSA-6xc2-mj39-q599
- The target version predates the fix. The Lab must retain the real Strapi admin controller and query behavior.

### CVE-2019-19609 — plugin-install command injection

- Affected Strapi versions: before `3.0.0-beta.17.8`.
- Root cause: the admin plugin-install and uninstall controllers do not validate the plugin name before passing it into the Strapi CLI install/uninstall command.
- The upstream fix adds an allowlist for plugin names: https://github.com/strapi/strapi/pull/4636
- Advisory: https://github.com/advisories/GHSA-9p2w-rmx4-9mw7
- Exploit reference: https://www.exploit-db.com/exploits/50239
- The affected CLI path is also part of the chain: `packages/strapi/lib/commands/install.js` builds package arguments from the caller-supplied plugin name and invokes npm installation. The Admin controller forwards the plugin value to the Strapi CLI without validation.
- Upstream fix: https://github.com/strapi/strapi/pull/4636 adds an allowlist for plugin names. The Lab must retain the vulnerable upstream controller and CLI implementation; no imitation API or custom command-execution endpoint is allowed.

## User Flag and SSH behavior

- Original User Flag path: `/home/developer/user.txt`.
- Original owner/mode: `developer:developer 0444`. The file is readable by the `strapi` process.
- The original Strapi database credentials are `developer:#J!:F9Zt2u`; they authenticate to the local database. They are not a working SSH password for the Linux `developer` account.
- The intended port-forwarding path is SSH as `strapi`, after adding the player's own public key to the `strapi` account's `authorized_keys`.
- The reconstruction sets the `strapi` home to `/opt/strapi` and keeps `/opt/strapi/.ssh` writable by that account.
- Do not add a fake reusable Developer SSH password.

## Internal Laravel application and Root stage

- Original Laravel listener: `127.0.0.1:8000`; it is not exposed through the public network.
- Laravel framework version shown in the debug page: `8.43.0`.
- PHP runtime observed by primary sources: `7.4.22` (another report records 7.4.18).
- The `/profiles` error page reveals `/home/developer/myproject/resources/views/profile/index.blade.php`; Laravel logs are under `/home/developer/myproject/storage/logs/laravel.log`.
- The original application is in debug mode and the Laravel service runs as root.
- Vulnerability: CVE-2021-3129, caused by vulnerable Ignition solution file operations and PHAR deserialization.
- Affected Ignition versions include `2.5.0` through versions before `2.5.2`; target `facade/ignition 2.5.1`.
- NVD: https://nvd.nist.gov/vuln/detail/CVE-2021-3129
- GitHub advisory: https://github.com/advisories/GHSA-4qwp-7c67-jmcc
- Original Laravel source tree was not independently available. The reconstruction uses the genuine Laravel 8.43.0 framework and genuine Ignition 2.5.1 package, plus a minimal profile view that reproduces the observed debug disclosure. It does not claim byte-for-byte identity with the unavailable source.

## Explicit reconstruction deviations

| Component | Original evidence | Reconstruction |
|---|---|---|
| OS | Ubuntu 18.04 | Debian 11 Bullseye |
| Nginx | 1.14.0 Ubuntu | Debian Bullseye package |
| OpenSSH | 7.6p1 Ubuntu | Debian Bullseye package |
| Database server | MySQL 5.7.35 | MariaDB 10.5 |
| Strapi | 3.0.0-beta.17.4 | Exact version |
| Node.js | 12.22.5 | Exact version |
| Laravel | 8.43.0 | Exact version |
| PHP | 7.4.22 / 7.4.18 | 7.4.22 |
| Ignition | Before 2.5.2 | 2.5.1 |

The MariaDB substitute must pass the real Strapi Bookshelf integration tests. These OS/database substitutions must be disclosed; they must never be presented as exact original versions.

## Flag boundaries

- User Flag: `/home/developer/user.txt`, owner `developer:developer`, mode `0444`.
- Root Flag: `/root/root.txt`, owner `root:root`, mode `0400`.
- Exactly two Flag boundaries. Do not add an artificial Web Flag.
- Flag values are static, versioned, generated once, baked into the image and synchronized with Challenge answers.

## Validation record

- CI run 48361696738 passed Docker build, health checks, Strapi startup, admin bootstrap/login, SSH public-key authentication, local forwarding, Laravel debug-page disclosure, listener binding checks, Flag file permissions and container restart recovery.
- Observed image size: approximately 455 MB; steady-state sample: approximately 228 MiB and 49 PIDs in the GitHub Actions runner.
- CI run 48373788190 passed the Strapi checks, Laravel debug-page disclosure, and Ignition health-check response, then failed because the workflow used `artisan route:list` to look for an HTTP route. Ignition 2.5.1 intentionally skips registering housekeeping routes when `runningInConsole()` is true. The workflow now verifies the HTTP endpoint directly with an empty JSON request and checks the expected validation response. This correction is committed as `3ba9a8c667f539e526e15cd5a66ccd6dd436b71d`.
- CI run 48366677540 failed after the Laravel debug-page disclosure check. The workflow incorrectly required `can_execute_commands=true` from Ignition's health endpoint. In Ignition 2.5.1 this field is a diagnostic produced by invoking Artisan's `help --version` command and checking its output; it is not a vulnerability or exploit-success indicator. The workflow now validates the response schema and separately checks the solution route. The corrected workflow has not yet been rerun.
- CI run 48383046352 passed after the deterministic recovery-token seed was removed. It verifies that bootstrap does not mention or assign a recovery token and that an ordinary invalid string token is rejected. This is a negative control, not proof that the object-type reset bypass was exercised.
- CI run 48380708184 passed the HTTP registration check for Ignition's execute-solution route and exercised the genuine MakeViewVariableOptionalSolution against a disposable Blade fixture in /tmp. This confirms the normal solution file-write path; it does not exercise PHAR deserialization or prove CVE-2021-3129 end-to-end.
- The latest image sample was 506,622,206 bytes; steady-state sample was 231 MiB and 51 PIDs in the GitHub Actions runner.
- This is runtime acceptance only. The complete Strapi-to-User and Ignition-to-Root exploitation chains have not yet passed end-to-end acceptance; do not treat the Lab as release-ready until they do.
