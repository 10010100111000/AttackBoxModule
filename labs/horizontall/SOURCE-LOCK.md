# Horizontall source lock and evidence

## Original machine evidence

- Platform/source identity: Hack The Box, Horizontall, Linux / Easy.
- Release date: 2021-08-28.
- Primary technical walkthrough: https://7rocky.github.io/en/htb/horizontall/
- Corroborating walkthrough: https://0xdf.gitlab.io/2022/02/05/htb-horizontall.html
- Original public network surface: TCP 22 (OpenSSH 7.6p1 Ubuntu 4ubuntu0.5) and TCP 80 (Nginx 1.14.0 Ubuntu).
- Original hostnames are retained here only for maintainer provenance. They must not appear in player-facing TryToPwn content.
- 7Rocky directly records the public Vue.js site, the API hostname in the JavaScript bundle, Strapi routes and version, the User Flag permissions, the Strapi MySQL configuration, the loopback listeners and the Laravel/Ignition root path.

## Public application and Strapi

- Public site: static Vue.js application served by Nginx.
- Hidden API virtual host: discovered in the compiled JavaScript bundle.
- Strapi release: `3.0.0-beta.17.4`.
- Observed Node.js runtime: `12.22.5`.
- Original Strapi database adapter: Bookshelf / MySQL.
- Original MySQL version: `5.7.35-0ubuntu0.18.04.1`.
- Original Strapi database: `strapi`, bound to loopback TCP 3306.
- Strapi binds to loopback TCP 1337 and is reverse-proxied by Nginx.
- Public API behavior includes a real `/reviews` collection, a forbidden `/users` route, and the actual Strapi admin interface.

### Vulnerabilities

1. **CVE-2019-18818 — administrator password-reset flaw**
   - Strapi releases before `3.0.0-beta.17.5` are affected.
   - The vulnerable behavior is in the real Strapi admin authentication controllers.
   - Advisory: https://github.com/advisories/GHSA-6xc2-mj39-q599

2. **CVE-2019-19609 — plugin-install command injection**
   - Strapi releases before `3.0.0-beta.17.8` are affected.
   - The actual admin plugin-install controller passes the supplied plugin name to the Strapi install command without the later input validation.
   - Advisory: https://github.com/advisories/GHSA-9p2w-rmx4-9mw7
   - Upstream fix: https://github.com/strapi/strapi/pull/4636

The target version `3.0.0-beta.17.4` predates both fixes. The implementation must preserve these upstream controller paths; do not replace them with custom routes or payload-matching behavior.

## User Flag permissions — evidence reconciliation

- 7Rocky records `/home/developer/user.txt` as `-r--r--r--` (mode `0444`) and then successfully reads it from the `strapi` shell. This is the selected evidence for the reproduction.
- 0xdf's walkthrough has an inconsistent directory listing showing mode `0400`, followed by a successful `cat` as `strapi`. Do not use that isolated permission line as the reproduction target.
- Preserve the original path and mode `0444`; do not create a second copy of the User Flag in the Strapi home directory.

## Internal Laravel application

- Original listener: `127.0.0.1:8000`; it is not a public service.
- PHP runtime evidence: 7Rocky reports `7.4.22`; 0xdf reports `7.4.18`. Use 7.4.22 as the target and verify the final image.
- Laravel: version 8.x. One public report identifies 8.43.0; the exact original patch is not independently confirmed.
- The debug exception page reveals the Laravel application path and log location.
- Vulnerability: CVE-2021-3129, Laravel Ignition remote code execution through unsafe file operations and PHAR deserialization.
- Affected Ignition versions: before 2.5.2. Pin `facade/ignition 2.5.1` for the intended vulnerable path and verify it against the real debug handler.
- NVD: https://nvd.nist.gov/vuln/detail/CVE-2021-3129
- GitHub Advisory: https://github.com/advisories/GHSA-4qwp-7c67-jmcc
- The original Laravel source tree was not independently available. Reconstruct only the observed route behavior with the real Laravel framework and real vulnerable Ignition dependency; document this boundary.

## Flag boundaries

- User Flag: `/home/developer/user.txt`, owned by `developer`, mode `0444`; readable by the Strapi foothold.
- Root Flag: `/root/root.txt`; retrievable only after the actual Laravel/Ignition root execution path.
- Exactly two original Flag boundaries. Do not add an artificial Web Flag.

## Reconstruction and packaging boundaries

- Player-facing domains are `horizontall.test` and `api-prod.horizontall.test`; no original `.htb` hostname in Challenge text, hints, or player documentation.
- Reconstruct the static Vue.js site from observed behavior; do not claim the original source bundle is reproduced byte-for-byte.
- The original Laravel source is unavailable; use real Laravel 8 and Ignition 2.5.1, with the minimal observed debug route.
- Prefer the exact original MySQL 5.7.35 package. If a compatible MySQL/MariaDB packaging substitute is unavoidable, record it as a deviation and validate the Strapi Bookshelf behavior.
- Final OS and package versions must be read from the built image. Never infer exact parity from the base-image tag alone.
- One container is the delivery unit. Strapi, MySQL and Laravel remain loopback-only; public ports are limited to 22 and 80.
