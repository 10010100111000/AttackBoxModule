# HTB Pollution — Lab production

Status: research and implementation started; not released.

## Source and fidelity

- Official HTB synopsis: https://www.hackthebox.com/machines/Pollution
- Primary technical walkthrough: https://0xdf.gitlab.io/2023/07/01/htb-pollution.html
- The machine is retired. This Lab is an authorized educational reconstruction.
- The original host is identified as Debian 11 Bullseye from OpenSSH 8.4p1 Debian 5+deb11u1 and Apache 2.4.54. The original kernel observed by the author is 5.10.149-2.
- Original public observations show three externally reachable services: SSH/22, HTTP/80 and authenticated Redis/6379.
- Original virtual hosts: collect.htb, forum.collect.htb and developers.collect.htb.
- Do not claim byte-for-byte source recovery. The public walkthrough provides observed routes, configuration, source excerpts and attack behavior, but not a complete export of the original websites or all source trees.

## Intended learning boundaries

1. Web discovery and identity: public company site, registration/login, employee forum (MyBB), attached Burp history export, and role-management API.
2. Blind XXE: XML external entity processing, external DTD loading, parameter entities and out-of-band file disclosure.
3. Redis-backed PHP sessions: identify the Redis session handler and demonstrate how session state is stored and interpreted.
4. PHP include and filter chain: unsafe page include plus PHP stream filters, resulting in code execution as www-data.
5. FastCGI/PHP-FPM: distinguish the www pool from a loopback-only victor pool; understand FastCGI request parameters and local service trust boundaries.
6. Node.js API: inspect an internal Express API and trace untrusted JSON merge into a child-process execution context; prototype pollution leads to root execution.

## Runtime fidelity requirements

- Keep all services inside one Linux Docker target. Do not publish Redis, PHP-FPM or the Node API directly to the host.
- Use real Apache, PHP-FPM, Redis, MyBB-compatible forum behavior and Node.js/Express components. No payload-switching endpoints or simulated command output.
- Preserve the three original hostnames using the platform's target-host mapping approach.
- Redis should be authenticated and loopback-only unless original evidence establishes otherwise.
- The victor PHP-FPM pool must be a real pool with its own UID and a loopback FastCGI listener.
- The internal Node API must run under the intended root identity inside the isolated target container, not on the Docker host.
- The prototype-pollution sink must use a real vulnerable merge/gadget path and an actual child-process consumer. Pin the exact vulnerable dependency version only after confirming it from source evidence.
- Reconstruct normal business flows, including registration/login, forum threads and attachments, company site navigation, admin API management, and the developers portal. Clearly distinguish observed original behavior from reasonable reconstruction additions.

## Current evidence status

| Area | Evidence | Status |
|---|---|---|
| OS / public services | 0xdf enumeration: Debian 11 inference, OpenSSH 8.4p1, Apache 2.4.54, Redis | Confirmed from public observation |
| Main + forum + developers vhosts | 0xdf host discovery and screenshots | Confirmed |
| MyBB forum / Burp history attachment | 0xdf forum enumeration | Confirmed |
| Blind XXE / external DTD exfiltration | 0xdf reproducible callback evidence | Confirmed |
| Redis-backed PHP session | PHP bootstrap excerpt and Redis session keys | Confirmed |
| PHP filter-chain execution | 0xdf walkthrough | Confirmed |
| PHP-FPM victor pool on 127.0.0.1:9000 | PHP-FPM process/config excerpt | Confirmed |
| Root-owned Express API on 127.0.0.1:3000 | Process and source excerpt | Confirmed |
| Exact Node/Lodash dependency versions | Full package lock not yet independently pinned | Research required |
| Complete original application source | Not publicly recovered in the reviewed sources | Reconstruction required |
| Docker resource profile / health checks | Not measured | To be implemented and tested |
| Versioned Flags / Challenge documents | Not created | Pending |

## Normal business acceptance plan

- Company site: home, contact/about information, account registration, login and authenticated home.
- Employee forum: forum index, thread list, member list, thread details, attachment access and authenticated download behavior.
- Admin portal: role-management view and API management form; ordinary invalid requests must fail naturally.
- Developers portal: HTTP Basic authentication, login/session flow, dashboard and page navigation.
- Internal API: registration, login, client route, admin message listing/sending and API documentation.
- Every visible navigation item and form must have a real route and meaningful behavior; no dead links or fake success responses.

## Next implementation gates

1. Complete source/behavior map and dependency pinning; record unknowns rather than guessing.
2. Build the ordinary web applications and internal services, then smoke-test normal paths.
3. Implement the real vulnerabilities at the actual trust boundaries.
4. Add a versioned Flag manifest and bind each Quiz answer to the same fixed value.
5. Run target startup/health/port/business/Flag-write checks plus any additional player-path E2E kept for this Lab.
6. Write the single Lab writeup master and derive Challenge writeups using the repository sync script.
