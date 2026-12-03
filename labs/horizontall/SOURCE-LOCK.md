# Horizontall source lock and evidence

## Original machine

- Platform: Hack The Box
- Machine: Horizontall
- OS / difficulty: Linux / Easy
- Release: 2021-08-28
- Primary walkthrough: https://7rocky.github.io/en/htb/horizontall/
- Additional walkthrough: https://htb.haydenhousen.com/machines/horizontall
- Original network surface: TCP 22 (OpenSSH 7.6p1) and TCP 80 (Nginx 1.14.0)
- Original domains: `horizontall.htb`, `api-prod.horizontall.htb` (documentation only; never use these in player-facing TryToPwn content)

## Vulnerable Strapi application

- Exact release: `strapi@3.0.0-beta.17.4`
- Upstream source tag: https://github.com/strapi/strapi/tree/v3.0.0-beta.17.4
- Upstream package metadata confirms the package version and Node/npm engine requirements (Node >=10, npm >=6).
- Observed target runtime: Node.js 12.22.5.
- Original DB config: Strapi Bookshelf / MySQL, database `strapi`, loopback MySQL service. Public walkthrough records MySQL 5.7.35 and the config file under the Strapi app.
- Public `/reviews` endpoint returns real Strapi content; `/users` is forbidden; `/admin` is the actual Strapi admin UI.
- `/admin/init` reports `3.0.0-beta.17.4`.

### Vulnerabilities

1. **CVE-2019-18818 — password-reset mishandling**
   - Affects Strapi before `3.0.0-beta.17.5`.
   - Strapi source locations: `packages/strapi-admin/controllers/Auth.js` and `packages/strapi-plugin-users-permissions/controllers/Auth.js`.
   - Advisory: https://github.com/advisories/GHSA-6xc2-mj39-q599
   - Nuclei reference: https://github.com/projectdiscovery/nuclei-templates/blob/main/http/cves/2019/CVE-2019-18818.yaml

2. **CVE-2019-19609 — plugin install command injection**
   - Affects Strapi before `3.0.0-beta.17.8`.
   - The admin plugin install route fails to sanitize the plugin name before it reaches command execution.
   - Advisory: https://github.com/advisories/GHSA-9p2w-rmx4-9mw7
   - Upstream fix reference: https://github.com/strapi/strapi/pull/4636

The original path chains the unauthenticated password-reset flaw to an authenticated admin plugin-install RCE. The implementation must preserve the actual upstream vulnerable code path, not create a custom route.

## Internal Laravel application

- Original listener: `127.0.0.1:8000`, not exposed to the public network.
- PHP observed: 7.4.22 in the original machine service fingerprint.
- Laravel: 8.x; one public walkthrough reports 8.43.0. Exact original patch must be confirmed before claiming a precise match.
- Laravel debug mode is enabled and the debug exception exposes the project path and log location.
- CVE: CVE-2021-3129, Laravel Ignition remote code execution through insecure file operations and PHAR deserialization.
- NVD: https://nvd.nist.gov/vuln/detail/CVE-2021-3129
- GitHub Advisory: https://github.com/advisories/GHSA-4qwp-7c67-jmcc
- The advisory affects Ignition versions before 2.5.2. The reconstruction must pin a genuinely vulnerable Ignition release (target 2.5.1) and verify the exploit against the real debug handler.

## Flag boundaries

- User Flag: original path `/home/developer/user.txt`; the original file is world-readable and can be read by the `strapi` foothold.
- Root Flag: `/root/root.txt`; must only be retrievable through the actual Laravel/Ignition root execution path.
- Do not invent an extra Web Flag. If two Challenges are used, Web/User foothold and Root are separate learning objectives; the User Flag is not randomized or duplicated.

## Reconstruction differences to disclose

- Original Laravel source code was not public in the sources reviewed; reconstruct the minimal real Laravel application behavior required to expose the vulnerable Ignition debug route and document that it is a reconstruction.
- TryToPwn hostnames are `horizontall.test` and `api-prod.horizontall.test`; the original HTB hostnames must not appear in player-facing content.
- The exact OS/database/package patch versions must be recorded from the final image. Do not claim exact Ubuntu 18.04 / MySQL 5.7.35 parity unless the container actually runs those versions.
- One container is the delivery unit; internal services remain loopback-only.
