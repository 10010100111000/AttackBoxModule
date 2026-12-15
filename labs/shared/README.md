# HTB Shared — released Lab

Merged into `main` via PR #237 (`e5017890`). Versioned release 0.1.0 contains three distinct baked Flags synchronized with four Challenges: one integrated challenge and three focused objectives. Each focused objective starts from the public storefront on a fresh target; it does not require a previously completed Challenge or retained player state. Per-Challenge writeups are generated from the stage-marked Lab master via `scripts/sync_challenge_writeups.py`. The GHCR image is published.

## Current acceptance

**Latest main-branch player-path E2E passed:** [GitHub Actions run 47617917491](https://github.com/10010100111000/AttackBoxModule/actions/runs/47617917491). The PR checks, versioned release validation, curriculum checks and Challenge writeup consistency also passed. The image was published by [run #47617917475](https://github.com/10010100111000/AttackBoxModule/actions/runs/47617917475).

- One Debian 11 target image builds and becomes healthy.
- Image size: 150,635,038 bytes (about 143.6 MiB).
- Observed target memory during acceptance: 83.53 MiB; 26 PIDs.
- One independent non-root attacker container reaches the target through an internal-only Docker network.
- No target ports are published to the runner host; Redis is reachable only through SSH local forwarding.

The historical main-branch release acceptance covers four groups on one target. The audit-branch acceptance now replays the focused Web, User and Root objectives against three separate fresh target containers, starting each time from the public storefront and stopping at that objective's Flag. The integrated Shared Challenge still validates the complete Web → User → Root chain. **Audit-branch independent-path acceptance passed:** [Shared versioned release Run #36](https://github.com/10010100111000/AttackBoxModule/actions/runs/49668624412). The workflow confirmed all three focused objectives against separate clean targets, including exact Flag boundaries and the full integrated Root chain.\n\nThe versioned release acceptance covers four groups:

1. Normal storefront and checkout business: home, categories, search, product detail, cart add/update, checkout, persisted test order, Help, About and Contact.
2. Three-column checkout Cookie SQL injection: the second UNION column returns the versioned Web Flag and the original user/hash record; SSH password reuse reaches james_mason.
3. IPython 8.0.0 cross-user startup: a file placed under /opt/scripts_review/profile_default/startup executes as dan_smith; the versioned User Flag is readable, the compiled Go helper is usable, and the root cron cleanup removes the injected startup file after its five-second delay.
4. Redis: the Go helper reveals the Redis credential, SSH forwarding reaches loopback-only Redis 6.0.15, and Debian CVE-2022-0543 is verified through both the original luaopen_os/os.execute path and the luaopen_io/io.popen output-capture path. Both execute as uid=0 and the versioned Root Flag is retrieved. The target uses MariaDB 10.5.15 and Redis 6.0.15, matching the observed machine versions.

## Original attack path

1. **Web:** browse the storefront, add a product to the cart, and continue to the separate checkout host. The custom_cart cookie stores product codes and quantities. The checkout endpoint interpolates each cookie key into a three-column SQL query; the second column is reflected. The original checkout schema is reconstructed with product(id, code, price) and user(id, username, password). The user row contains james_mason and the MD5 hash fc895d4eddc2fc12f995e18c865cf273; the recovered password is reused for SSH. A separate challenge_flag table is a documented TryToPwn addition for the Web-stage Flag.
2. **User:** james_mason belongs to the developer group and can write in /opt/scripts_review. A scheduled task changes to that directory and runs IPython 8.0.0 as dan_smith. CVE-2022-21699 allows a startup file under the current working directory's profile_default/startup path to execute as dan_smith.
3. **Root:** dan_smith belongs to sysadmin and can execute /usr/local/bin/redis_connector_dev. The Go helper authenticates to loopback Redis and requests INFO. The Redis password can be recovered by inspecting the compiled helper. Redis 6.0.15 is loopback-only. Debian CVE-2022-0543 permits loading a Lua C module outside the intended sandbox; the E2E verifies the original luaopen_os/os.execute command-execution path and the secondary luaopen_io/io.popen output-capture path.

## Web reconstruction

The original public storefront is described as PrestaShop-based in secondary writeups. Its full original source snapshot has not been independently recovered. This prototype reconstructs the observed normal business flow rather than claiming byte-for-byte PrestaShop reproduction:

- homepage and product catalogue;
- category filters and search;
- product detail and add-to-cart;
- cart quantity updates and removal;
- separate checkout host and test-payment form;
- persisted local test orders;
- Help, About and Contact pages. Contact messages are stored in MariaDB.

Help/About/Contact, order persistence and the separate storefront database are documented reconstruction additions. They are not claimed to be original HTB routes or checkout tables. Replacing the custom storefront with the real PrestaShop 1.7.8.6 package remains a possible fidelity improvement, but would increase image size and is not included in the current 143.6 MiB prototype. The checkout schema keeps the original three-column product table and three-column user table; the additional challenge_flag table is a TryToPwn Web-stage Flag addition. The checkout SQL injection itself is a real SQL interpolation flaw against MariaDB, not a payload switch or mock endpoint.

## Independent desktop browser review

`.github/workflows/shared-frontend-review.yml` builds the real multi-service target and runs a separate Chromium browser on an isolated Docker network. The 1440×1000 desktop review covers the public storefront, category/search/product pages, cart add/update, the secure cross-subdomain checkout cookie, a local test order, and Help/About/Contact. It uses synthetic customer and test-payment data only; no payment gateway is contacted and no SQL-injection payload or Flag is exercised. Screenshots and a check report are uploaded as a workflow artifact.

## Runtime and fidelity

- Debian 11 Bullseye base. MariaDB 10.5.15 is pinned from the 2022-04-01 Bullseye snapshot; Redis 6.0.15 is pinned from the 2022-02-15 snapshot.
- IPython is pinned to 8.0.0, an affected release for CVE-2022-21699.
- The Redis process runs as root inside the target container to preserve the original observed service identity. This is container root, not host root.
- Redis binds to 127.0.0.1 and is not exposed as a container port. Learners reach it through SSH local forwarding.
- The Go helper is a local source reconstruction of the original binary's observed AUTH -> INFO behavior. It is not the original ELF.
- The observed five-second root cleanup behavior is reproduced in /root/c.sh and verified by E2E. The original /root/c.sh source itself is not available; this is a behavioral reconstruction.
- The current E2E verifies both luaopen_os/os.execute (the original primary proof) and luaopen_io/io.popen (the output-capture proof).

## Release status

- PR #237 is merged into `main`: [merge commit e5017890](https://github.com/10010100111000/AttackBoxModule/commit/e5017890dee85fd13b092b5299de33a9f9586184).
- GHCR latest image: `ghcr.io/10010100111000/attackbox-labs:shared-latest`.
- Immutable image tag: `ghcr.io/10010100111000/attackbox-labs:shared-sha-e5017890dee8`.
- Image digest: `sha256:5f7cc8b2076ca51d2b60fc4c74f96c18afbe3b271834307c723bcbcca9aa2e16`.
- Main-branch full E2E: [run #47617917491](https://github.com/10010100111000/AttackBoxModule/actions/runs/47617917491).
- Main-branch GHCR publication: [run #47617917475](https://github.com/10010100111000/AttackBoxModule/actions/runs/47617917475).
- Independent desktop browser review is tracked separately from the player-path E2E; the first audit-branch browser run is pending.\n- The current audit-branch run is the release gate for the independent Challenge paths; historical main-branch E2E evidence does not replace it.

Remaining source-provenance boundaries:
- The original PrestaShop front-office source/package and original Go ELF have not been recovered; the storefront and Go helper are documented functional reconstructions.
- The original `/root/c.sh` source has not been recovered; its observed five-second cleanup behavior is reproduced and E2E-verified.
- Startup time has not yet been measured.

## Fidelity review — 2026-12-06

Release 0.1.0 is merged and published. The latest main-branch E2E passed with MariaDB 10.5.15, Redis 6.0.15 and all three immutable Flags. The original cleanup file, Go ELF and PrestaShop source remain provenance boundaries.

- **Redis Lua boundary:** the E2E now tests both paths from the canonical 0xdf walkthrough: luaopen_os/os.execute for command execution and luaopen_io/io.popen for returned command output. Both are verified as uid=0, and the Root probe is retrieved.
- **IPython cleanup race:** public process traces show a root cron helper running alongside the dan_smith IPython task. The helper waits five seconds and then clears the contents of /opt/scripts_review. The prototype now reproduces this timing, schedules the root task every minute, aligns the E2E injection after the previous cleanup, and verifies that the startup file is removed after execution.
- **Original cleanup source:** the observable cleanup behavior is corroborated by public process traces, but the original /root/c.sh file itself has not been recovered. Any reproduction should be described as behaviorally reconstructed, not as the original file. The current E2E proves the reconstructed behavior, not byte-for-byte source recovery.

References:
- [0xdf — HTB Shared](https://0xdf.gitlab.io/2022/11/12/htb-shared.html)
- [0xPThree — HTB Shared](https://github.com/0xPThree/0xpthree.github.io/blob/915bcf2c08f079694e2eff56e1b0fc9d4dbe75eb/posts/2022-08-25-htb-writeup-shared/2022-08-25-htb-writeup-shared.qmd)
- [pencer.io — HTB Shared](https://pencer.io/ctf/ctf-htb-shared/)
