# Horizontall — single-container Linux Lab

**Latest engineering/runtime CI:** run [#114](https://github.com/10010100111000/AttackBoxModule/actions/runs/48520312075) passed on commit `3f971c834c1f52522f32a925f929cf7777486f3e`. It builds the isolated player image and verifies the post-foothold SSH, User Flag and Laravel pivot path.

**Verified scope:** versioned Flag/Challenge mapping, ordered knowledge-question and Flag Quiz validation, concise public copy and approved taxonomy tags, writeup COMMON/STAGE structure and mapping, Docker build, runtime health, public site/API behavior, Strapi admin bootstrap/login and protected route, Bookshelf 0.15.2 object-filter behavior, Vue 2.6.14 frontend loading, three seeded review records, CORS response contract, Chromium 133 / Playwright 1.50.1 DOM rendering, post-foothold SSH access and local forwarding (the CI harness directly provisions its one-use SSH key; this does not validate Strapi plugin-install RCE), Laravel debug disclosure, Ignition route/health checks, benign solution write, Flag permissions/content (including explicit denial of Root Flag reads to both `strapi` and `developer`), MariaDB first-start initialization, listener boundaries and restart recovery.

**Acceptance boundary:** the audit branch now passes the complete external-player chain in [CI #49276017685](https://github.com/10010100111000/AttackBoxModule/actions/runs/49276017685). A separate pristine target is attacked from the public HTTP entry: the player discovers the API hostname from the public JavaScript bundle, obtains the Strapi administrator JWT through the real reset flaw, installs its own SSH key through the vulnerable plugin installer, retrieves the exact User Flag over SSH, forwards the loopback Laravel service, and runs the pinned CVE-2021-3129 / PHPGGC PHAR proof to execute as UID 0 and retrieve the exact Root Flag. No key is provisioned with `docker exec`, and no target Flag is read directly from the container. The PHAR conversion issue was caused by Ignition's exception logging truncating the long `viewFile` argument to 15 characters; the pinned PoC is now prefixed with 16 ASCII `A` bytes so the truncated log context does not cut a quoted-printable sequence. The complete Web → User → Root player chain is now verified on this audit branch.

**Writeup state:** the Lab master has the required COMMON/STAGE extraction markers. The complete player-side chain now has CI evidence; the master writeup and per-Challenge writeups still require final content review before regeneration/publication. Do not publish a partial image or claim GHCR/Worker deployment from this CI result.

**Latest resource sample:** image size `1,297,440,588` bytes (approximately `1.21 GiB`); steady-state memory `227.5 MiB`; `51` PIDs, measured by CI #48498617104 on the GitHub Actions runner. `COPY --chown` removed the 368 MB recursive-`chown` layer, and deferring MariaDB data-directory initialization to container startup removed another approximately 111 MiB without removing runtime components. These are not production-host benchmarks.

**Release status:** [PR #270](https://github.com/10010100111000/AttackBoxModule/pull/270) is open for engineering delivery and manual verification. No image has been published. The branch is synchronized with the current `main` and is 0 commits behind. The curriculum catalog records Horizontall as `partial`, with no `validated_skills`; do not count its implemented components as verified coverage until the remaining player-side exploit stages pass. The shared image workflow explicitly excludes Horizontall from automatic push publication; publish only after manual acceptance through an explicit workflow dispatch.

## Evidence-backed attack path

1. Inspect the public static site and its JavaScript bundle. Discover the API virtual host instead of receiving it in the initial Challenge prompt.
2. Identify the genuine Strapi `3.0.0-beta.17.4` admin interface. The version is affected by CVE-2019-18818 (unsafe reset-token query handling) and CVE-2019-19609 (plugin-install command injection).
   The initial administrator is created without a pre-seeded recovery code. Bookshelf Sync.first() omits plain-object query attributes, so an object-valued reset code removes the token filter and can select the first administrator record.
3. The intended foothold uses the real Strapi administrator reset and plugin-install controllers to obtain the `strapi` process context.
4. Read the existing `/home/developer/user.txt` file. It is mode `0444`, owned by `developer`, and readable by the `strapi` account.
5. Add the player's own SSH public key to the `strapi` account's `authorized_keys`. Use SSH local forwarding to reach the Laravel service bound to `127.0.0.1:8000`.
6. Inspect the Laravel debug page at `/profiles`. It reveals the application and log paths. The application uses Laravel 8.43.0 and the real vulnerable `facade/ignition 2.5.1` package with `APP_DEBUG=true`.
7. The intended Root stage uses CVE-2021-3129 in the actual Ignition solution endpoint.

The original database credential `developer:#J!:F9Zt2u` is for the MySQL-compatible database only; it is **not** a working SSH password for the Linux `developer` account. SSH key authentication is available for `strapi` so the local-only Laravel service can be reached without adding a fake developer password.

The original Laravel source tree was not publicly available. This Lab uses the genuine Laravel 8.43.0 framework and Ignition 2.5.1 packages, with a minimal profile view that reproduces the observed debug error and path disclosure. It does not claim byte-for-byte identity with the original application.

## Runtime topology

- One Linux Docker image and one runtime container.
- Public listeners: HTTP 80 and SSH 22.
- Loopback-only listeners: Strapi 1337, MariaDB 3306, Laravel 8000.
- Nginx routes `horizontall.test` to the static site and `api-prod.horizontall.test` to Strapi.
- The exact Strapi 3.0.0-beta.17.4 admin panel is built in a separate Node 14.21.3 build-only stage and served at `/admin`; the running target remains on Node 12.22.5.
- The Strapi public role is explicitly granted read-only `review.find` and `review.findOne`; user enumeration and all write actions remain denied.
- The public review endpoints are explicitly namespaced at `/reviews` and `/reviews/:id`; no catch-all root `/:id` route is used.
- Strapi runs as UID 1001 with home `/opt/strapi`; the application is `/opt/strapi/myapi`.
- Laravel runs as root, matching the privilege boundary required by the original Root stage.
- `developer` is UID 1000, has a locked SSH password, owns the User Flag, and owns the Laravel project directory.

## Fidelity and explicit packaging deviations

| Component | Target / build version | Notes |
|---|---|---|
| Strapi | 3.0.0-beta.17.4 | Exact vulnerable upstream release |
| Node.js | 12.22.5 | Exact observed runtime |
| Bookshelf connector | strapi-hook-bookshelf 3.0.0-beta.17.4 | Real Strapi database adapter |
| Knex | 0.19.5 | Pinned for Strapi 3 compatibility |
| MySQL driver | mysql 2.18.1 | Real MySQL protocol driver |
| Database server | MariaDB 10.5 (Debian Bullseye) | Packaging substitute for original MySQL 5.7.35; Strapi startup, database-backed admin bootstrap/login and public API smoke checks pass |
| Laravel | 8.43.0 | Original observed framework version |
| PHP | 7.4.22 | Matches one primary target observation |
| Ignition | 2.5.1 | Exact vulnerable package line |
| Monolog | 2.7.0 | Explicit compatibility pin for the intended PHAR gadget chain; checked against the generated Composer lock |
| Base OS | Debian 11 Bullseye | Packaging deviation from original Ubuntu 18.04 |
| Nginx / OpenSSH | Debian Bullseye packages | Newer distro package versions; not the vulnerability source |
| Public frontend | Original site: Vue.js | Reconstructed business UI using the genuine Vue 2.6.14 runtime; loads the real Strapi reviews API and renders its three seeded records. Layout/content are not claimed byte-for-byte identical |

The final image must report the versions it actually contains. Do not describe MariaDB as MySQL 5.7 or Debian as Ubuntu 18.04.

## Challenges and Flag mapping

- **Horizontall API and User — Web Security:** two knowledge checks grounded in the actual public reviews request and admin initialization response, followed by the Strapi password-reset flaw, plugin-install command injection, and the original User Flag.
- **Local Laravel Service — Linux Privilege Escalation:** a knowledge check grounded in the verified internal service listener, followed by SSH key authentication as `strapi`, local port forwarding, Laravel debug disclosure, CVE-2021-3129, and the Root Flag.

The question Quiz answers are not additional Flags. They check observations that are already part of the actual player path: the public API host, the reported Strapi version, and the internal Web service port. The Lab still has exactly two independent Flag boundaries; no artificial intermediate Flag was added.

Both Challenges share one target instance. The User Flag is generated once and referenced by both Challenges; the Root Flag is generated once. Static release values are baked into the image and synchronized with the Challenge quiz answers.

## Horizontall-specific test design

These checks are intentionally specific to this Lab; there is no generic cross-Lab test framework.

| Test | What it verifies |
|---|---|
| `tests/smoke.py` | Strapi version, public review API, public-role denial for user enumeration, frontend assets and CORS response contract |
| `tests/browser_smoke.js` | Real Chromium loads the public site, completes the cross-origin review request and renders the three exact review records and ratings |
| `tests/admin_login_smoke.py` | Initial administrator bootstrap and normal login |
| `tests/admin_reset_negative_smoke.py` | An ordinary invalid recovery code is rejected, the original administrator password still works and no reset token is written |
| `tests/bookshelf_object_filter_smoke.js` | The installed Bookshelf 0.15.2 query builder omits plain-object criteria but retains string criteria |
| `tests/vulnerable_source_fingerprint.sh` | Pinned vulnerable component versions and source fingerprints |
| `tests/ignition_solution_smoke.py` | Ignition 2.5.1's normal Solution route performs a benign write to a disposable Blade fixture |
| `tests/post_foothold_smoke.py` | From an isolated player container, verifies the `strapi` SSH identity, User Flag digest, Root Flag denial and SSH forwarding to Laravel; the workflow provisions the one-use key directly and does not test the preceding Strapi RCE |
| `tests/challenge_copy_check.py` | This Lab's question Quiz order, exact question answers, Flag order, taxonomy and public-copy restrictions |
| `tests/catalog_mapping_check.py` | Curriculum record, known skill IDs, Challenge paths and the rule that unverified skills remain outside `validated_skills` |
| `tests/writeup_structure_check.py` | Internal COMMON/STAGE draft, Challenge bodies and two-Flag manifest; generated Challenge writeups remain disabled until manual player-side acceptance |

CI #114 builds a separate player image on a dedicated Docker network. After the workflow directly appends a one-use SSH public key with `docker exec -u strapi`, that player container authenticates as `strapi`, reads and hashes the User Flag, confirms the Root Flag is unreadable, and reaches Laravel through SSH forwarding. This validates the post-foothold path only; it deliberately does not count as evidence for the Strapi password-reset or plugin-install exploit. The runtime workflow also checks listener boundaries, Flag permissions, MariaDB first-start initialization, image budget and container restart recovery. CI #100 passed the explicit Laravel log-file existence and ownership assertion, confirming a required precondition for the intended Ignition log-wrapper stage. These tests verify the engineering and observable component behavior. They do not replace the still-unverified positive Strapi exploit chain or Ignition PHAR-to-Root player E2E.

## Acceptance requirements

- Build the image from pinned application sources and start all services in one container.
- Verify Strapi version, admin bootstrap, public API and the real admin routes.
- Verify the User Flag is readable by `strapi` and Root Flag is not.
- Verify SSH public-key authentication as `strapi` and a working local tunnel to `127.0.0.1:8000`.
- Verify the Laravel debug page reveals `/home/developer/myproject/resources/views/profile/index.blade.php` and the log path.
- Separately validate both vulnerability stages against the real components before marking the machine E2E-complete.
- Verify both Flags, restart recovery, listener boundaries, image size, memory and PIDs.
- Only after the full chain passes: prepare one complete PR. Do not publish a partial image.
