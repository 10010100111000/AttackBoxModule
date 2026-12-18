# HTB Pollution — TryToPwn reconstruction

**Status:** merged into `main` by PR #244 and published through the main-branch image workflow. Implementation, full-chain validation and smoke acceptance passed. Independent desktop Chromium frontend review is tracked separately on `audit/main-frontend-review`.

## Source and fidelity

- Official machine: https://www.hackthebox.com/machines/Pollution
- Primary technical walkthrough: https://0xdf.gitlab.io/2023/07/01/htb-pollution.html
- Pollution is a retired HTB Linux machine. This Lab is an authorized educational reconstruction, not an official HTB image.
- Public enumeration identifies Debian 11 Bullseye, OpenSSH 8.4p1 Debian 5+deb11u1, Apache 2.4.54, and externally reachable SSH/22, HTTP/80 and authenticated Redis/6379.
- Original virtual hosts: `collect.trytopwn.test`, `forum.collect.trytopwn.test` and `developers.collect.trytopwn.test`.
- Original observations include MyBB forum, Redis-backed PHP sessions, PHP 8.1 FPM pools (`www` and `victor`), a loopback-only victor FastCGI listener on TCP/9000, and a root-owned Node.js/Express API on 127.0.0.1:3000.
- The public walkthrough documents the Redis credential `COLLECTR3D1SPASS`, developers Basic Auth `developers_group:r0cket`, role-management token in a Burp history attachment, and the API JWT signing key. These are source-backed training values, not platform secrets.
- MyBB 1.8.32 is pinned to upstream commit `c3c474a5b70f9fb4bb368b5b58c623b1c9e2fc16`. The complete original Collect/developers application source and original Node package lock were not publicly recovered; those application surfaces are reconstructed from observed routes, source excerpts and behavior.

## Runtime implementation

| Component | Implementation |
|---|---|
| OS family | Debian 11 Bullseye |
| PHP | PHP-FPM 8.1.13 from the official Bullseye image |
| Apache | Debian Bullseye package set pinned to the 2022-12-03 snapshot |
| Forum | Real upstream MyBB 1.8.32 |
| Database | MariaDB, with separate `webapp`, `developers`, `forum` and `pollution_api` databases |
| Session store | Real Redis with AUTH; TCP/6379 is part of the player-facing target surface |
| www PHP-FPM | Unix socket `/run/php/php-fpm.sock`, UID www-data |
| victor PHP-FPM | Real pool, UID/GID 1002, loopback-only `127.0.0.1:9000` |
| Internal API | Node.js 16.20.2 / Express, loopback-only `127.0.0.1:3000`, runs as container root |
| Prototype-pollution dependency | Lodash 4.17.4 is deliberately pinned as an affected version for this reconstruction; it is not claimed to be the exact original package-lock version |

The Redis port is intentionally reachable to players because it is an original exposed service. It is password-protected. PHP-FPM port 9000 and Node API port 3000 must remain loopback-only and must never be published by Docker or the platform.

Container root is not host root. The Node API runs as root only inside this isolated target container.

## Intended learning path

1. **Collect account and role workflow:** discover the company site, register and sign in, inspect the employee forum, download the Burp history attachment and use the recorded token against the role-management endpoint.
2. **Blind XXE:** submit XML to the real PHP XML parser, use an external DTD and out-of-band callbacks to disclose server-side files.
3. **Redis session manipulation:** identify the shared PHP session handler, inspect Redis session records and understand PHP's serialized session format.
4. **PHP filter-chain inclusion:** abuse the developers portal's unsafe page include and PHP stream filters to obtain code execution as www-data.
5. **FastCGI trust boundary:** distinguish the www-data pool from the loopback victor pool, use FastCGI request parameters and obtain a victor execution context.
6. **Node.js prototype pollution:** inspect the internal Express API, follow the untrusted JSON merge into a child-process call, and verify the real Node child-process gadget as container root.

## Business behavior requirements

- Collect site: public home, about, services, contact, registration, login, dashboard and sign-out.
- Employee forum: real MyBB install, registration/login, forum index, thread list, thread view and authenticated attachment download. The Burp history file is denied at its direct static URL and must be retrieved through MyBB's permission-checked attachment handler.
- Admin flow: token-protected role update and XML-based API management proxy. Invalid tokens and malformed XML must fail normally.
- Developers portal: Apache Basic Auth, separate application login, dashboard, project/docs/status/account pages and sign-out.
- Internal API: documentation, registration, login, client route, admin message listing and message submission.
- Every visible navigation item and form must have a real route. No fake success responses or payload-switching shims.

The main Collect site and developer login are reconstructed business surfaces; the forum, Redis, PHP-FPM, XML parser, FastCGI protocol and Node.js components are real services.

## Flags and release policy

The fixed release manifest is `flags/releases/0.1.0.json`. It contains separate Web, User and Root values:
- Web: stored in the real developers integration record and displayed through its normal dashboard.
- User: installed at `/home/victor/user.txt`, readable as victor.
- Root: installed at `/root/root.txt`, readable only in the container-root context.

Do not change a Flag value after the image release has been published. The release checker validates the fixed manifest and the image seed files.

## Challenges, Writeup and CI evidence

Three cumulative Challenges share this one Lab: `pollution-web` (Web Flag), `pollution-user` (Web + User Flags), and `pollution` (Web + User + Root Flags). Each Challenge starts from the three public virtual hosts and repeats its required earlier stages; no Challenge relies on another Challenge's completion record or pre-existing session. Their bodies live in the flat `challenges/<slug>/` layout; `writeup-challenges.json` maps each Challenge to the appropriate stages of the single Lab Writeup master.

The push/PR CI is smoke-only, matching the platform's Lab policy. It verifies image build, PHP/Node/Python syntax, service startup and health, ordinary business routes, exposed-port boundaries, fixed Flag placement and file permissions. It does not run the full exploitation chain.

The historical independent full player path passed on 2026-12-06. It starts from normal Collect and MyBB business flows, discovers the role token from the real Burp attachment, uses XXE to recover application configuration and the developer Basic Auth hash, cracks the hash offline, pivots through Redis Session, PHP Filter Chain, FastCGI and Node.js Prototype Pollution, and verifies the exact Web/User/Root Flags. Evidence: https://github.com/10010100111000/AttackBoxModule/actions/runs/47626643443. That historical run proves the integrated chain, but it did not prove that each Challenge stops at its own Flag boundary.

The full player path remains separate from push/PR CI. A local isolated runner is provided:

```bash
bash labs/pollution/tests/run-player-path.sh
```

It creates an internal Docker network, publishes no target ports, starts the target and runs the independent player-path client. It validates the forum attachment, role token, XXE, Redis session, PHP filter chain, FastCGI-to-victor, User Flag and Node.js prototype pollution to Root Flag.

The `.github/workflows/pollution-player-path.yml` workflow runs when the target runtime, player-path harness or its own workflow changes, and also supports `workflow_dispatch`. This keeps full-chain tests out of ordinary push/PR smoke CI while ensuring exploit-path changes trigger a fresh full-chain run. The full-chain result is a release prerequisite and must not be confused with normal CI smoke results. The audit branch now adds `POLLUTION_MODE=web|user|root`: Web mode stops immediately after the Web Flag, User mode repeats the public path and stops after the Victor Flag, and Root mode repeats both prior stages before the Node.js exploit. The player-path workflow runs all three modes against separate clean targets and validates each Challenge's category, tags, direct entry, host mapping, Hint and ordered Flag answers. The first independent-stage run #44 (Run 49475077707) verified the Web and User modes on separate clean targets, including exact Flag retrieval and stopping at each stage. Root reached API account registration but failed because the harness tried to reuse the Collect administrator session after Redis had replaced its session record with the Developers authentication record. The harness has now been corrected: Root mode creates the internal API user while the Collect administrator session is still valid, before the Redis rewrite; Web and User modes skip that Root-only setup. The corrected independent-stage run #47 (Run 49476822120) is the current gate. The historical integrated result is not used as a substitute.

## Verification gates

1. Pin and document all source/runtime dependencies; distinguish source-confirmed versions from reconstruction choices.
2. Build the image from the pinned Debian snapshot and run PHP/Node syntax checks.
3. Wait for MariaDB, Redis, both PHP-FPM pools, Apache, SSH, MyBB installation and the Node API.
4. Verify all ordinary business flows and access-control behavior.
5. Verify Redis is reachable with AUTH, while TCP/9000 and TCP/3000 remain unreachable from another container.
6. Keep push/PR CI limited to smoke checks. The separate manual player-path workflow has passed the XXE, Redis, PHP filter chain, FastCGI-to-victor and Node prototype pollution path.
7. Challenge documents, the single Writeup master, derived Challenge Writeups and competency mapping are now included.
8. PR review and merge remain pending. The existing `lab-images.yml` workflow performs a smoke/build-only check on PRs; merging to `main` automatically publishes `ghcr.io/10010100111000/attackbox-labs:pollution-latest` and a commit-pinned `pollution-sha-*` image.

## Project lab hostnames

The reconstruction uses `collect.trytopwn.test`, `forum.collect.trytopwn.test` and `developers.collect.trytopwn.test`. Apache, MyBB installer/seed settings, its parent cookie domain, generated forum business attachments, internal links, clients and network aliases use this same namespace. The original-machine observations in `source-lock.json` keep the historical `.htb` domains as source evidence; they are not target configuration. The normal desktop workflow now runs on scoped PRs and main changes.
