# HTB Nineveh — single-target reconstruction

**Status: deferred before implementation.** The current Worker target runtime does not expose Docker capabilities, so the original firewall-based port-knocking stage cannot be reproduced faithfully without a narrowly scoped `CAP_NET_ADMIN` capability. No fake application-level knock or privileged container will be used.

## Selection

Nineveh is the next viable candidate after excluding:
- Health, which already has a separate in-progress branch and must not be duplicated.
- Previous, Down and Cronos, which already exist in main.
- Facts, which depends on the Camaleon CMS direction previously deferred.
- Interpreter, which is intentionally last because it requires a Java stack.

Primary reference: https://0xdf.gitlab.io/2020/04/22/htb-nineveh.html

Independent corroboration:
- https://ilias1988.me/writeups/hackthebox/machines/nineveh/
- https://rana-khalil.gitbook.io/hack-the-box-oscp-preparation/linux-boxes/nineveh-writeup-w-o-metasploit
- https://trophyroom.thomaslaurenson.com/hackthebox/nineveh/

## Original path to reproduce

1. Enumerate distinct HTTP and HTTPS applications and discover the Department portal and phpLiteAdmin.
2. Recover the weak portal credentials using the real login forms and their response behavior.
3. Use genuine phpLiteAdmin/SQLite behavior to create a PHP-bearing database file, then include it through the Department notes path for a real www-data foothold.
4. Discover the embedded SSH key in the PNG/tar polyglot and the port-knocking configuration; use the knock sequence to reach SSH as amrois.
5. Reproduce the vulnerable root-run chkrootkit scheduled execution and obtain root through the actual /tmp/update behavior.

No SQL injection is claimed in the Department login; public evidence describes weak credentials and response-based username enumeration. Do not invent additional attack stages.

## Hard feasibility gates

- Preserve two distinct HTTP/HTTPS virtual hosts and the real phpLiteAdmin 1.9.x behavior.
- **Blocking finding (2026-12-04):** current Worker `TargetSettings` / `targets.Bundle` expose image, environment variables and resource limits only. `DockerEngine.Up` creates `HostConfig` with network mode, memory, CPU and PID limits, but no `CapAdd`. Authentic knockd -> iptables requires `CAP_NET_ADMIN`; the target cannot request it through the current contract. Do not use `--privileged`, fake an application-level knock toggle, or expose SSH permanently. Revisit only if the platform deliberately adds a narrowly scoped capability option.
- Pin and verify the exact vulnerable chkrootkit release/behavior. Public references disagree on package version; do not infer a version from the CVE alone.
- Reproduce the PHP 7-era application behavior using an isolated legacy runtime or a documented compatible reconstruction. Keep build tooling out of the runtime and measure the resulting image before deciding.
- The original Department application source is not established as publicly available. Reconstruct only its evidenced normal behavior and document that boundary; reuse genuine phpLiteAdmin source and preserve its license.
- Keep all target services in one Linux Docker target. No Worker deployment changes.

## Planned ordinary business checks

- HTTP landing page and HTTPS landing page/certificate.
- Department login, session state, notes page and logout/navigation behavior.
- phpLiteAdmin login, database listing, create/rename/table/field operations and persistence.
- Static image and normal assets load from the correct virtual host.
- Invalid credentials and invalid note selections return the observed class of error without dead links or fake success.

## Challenge / Flag design

Do not finalize the number or placement of Flags until the original stages and real privilege boundaries have been reproduced. Candidate boundaries are the Web execution identity, amrois SSH identity and root identity; each must be independently retrievable through its actual player-side boundary. CI-generated versioned Flags must be baked into the image/data and synchronized to every Challenge answer.

## Acceptance

One image, one target container, ordinary-business acceptance, health checks, versioned Flag consistency, and independent player-side E2E for every opened Flag stage. Do not merge or mark complete while any stage is unverified.

## Deferral decision (2026-12-04)

The current platform cannot grant the target container `CAP_NET_ADMIN`. The original knockd behavior changes per-source INPUT firewall rules after TCP SYN sequence 571, 290, 911; this cannot be implemented in the existing default container capability set. Since the user has explicitly kept Worker deployment/management outside this lab task, Nineveh is deferred rather than altering Worker code or weakening the original network boundary. The next candidate is Delivery.

Evidence: `attackbox/node/targets/engine.go` (`DockerEngine.Up` HostConfig) and `protocol/targets.go` (`TargetSettings`) in the current `10010100111000/attackbox` main branch. See also the official [Docker capabilities documentation](https://docs.docker.com/engine/containers/run/#runtime-privilege-and-linux-capabilities).
