# IronPulse / CrossFit source lock

## Research and reconstruction boundary

This Lab is an independent behavior-focused reconstruction based on public technical observations. No original machine image, proprietary application source, private repository, or original player-facing hostname is redistributed.

This document is developer-only provenance. It remains in the repository and is deliberately not copied into the target image or player-facing Challenge material. The original gym application's public source repository and a verifiable exact framework version were not found in the reviewed references. The research catalog's Laravel indicator remains unverified; this Lab uses independently authored PHP 8.2 pages and local CSS and does not claim Laravel version parity. No third-party website template, page source, image or CDN asset is reused.

The original environment's hostname is not used in target configuration, browser navigation, redirects, certificates, Challenge text or runtime tests.

## Source-first research and reuse ledger

| Evidence / component | Source | Version / license | Use and reuse boundary |
|---|---|---|---|
| Public CrossFit behavior | [0xdf write-up](https://0xdf.gitlab.io/2021/03/20/htb-crossfit.html); [JustAhmed write-up](https://justahmed.github.io/htb/CrossFit/); [zweilosec write-up](https://zweilosec.gitbook.io/htb-writeups/linux-machines/insane/crossfit) | Reference material only; no code or assets reused | Cross-check observable service relationships, browser review, FTP account workflow, password discovery and archive behavior. These sources are not copied into player-facing material. |
| Vulnerable command library | [mikehaertl/php-shellcommand v1.6.0](https://github.com/mikehaertl/php-shellcommand/tree/1.6.0) | v1.6.0; MIT | The real upstream Composer package is used by the newsletter worker. Its upstream source and MIT license are retained through Composer. |
| Vulnerability advisory and fix | [GHSA-c7fv-wv9f-cgjw](https://github.com/advisories/GHSA-c7fv-wv9f-cgjw); [upstream fix commit](https://github.com/mikehaertl/php-shellcommand/commit/8d98d8536e05abafe76a491da87296d824939076) | CVE-2019-10774; fix released in 1.6.1 | Confirms that 1.6.0 fails to escape the argument key in the affected call shape. The Lab intentionally pins 1.6.0; the fixed release is not used. |
| CI password-cracking tool | [Openwall John the Ripper Jumbo pinned commit](https://github.com/openwall/john/commit/a83fc6f5a6a47293cb0eeb9d2ed15f66beafc5a3) | Pinned commit; GPL-2.0-or-later with the upstream OpenSSL exception | Built from source only in the CI attacker image to provide the `sha512crypt` format. It is not copied into the target image. |
| Gym site and account portal | No verifiable original application source or licensed template found in the reviewed references | Independently authored PHP 8.2 and local CSS | The business pages, account portal, local development vhost and browser-review workflow are reconstructed from behavior. No original source, third-party template or external runtime CDN asset is reused. |
| Root archive utility | `labs/crossfit/dbmsg/dbmsg.c` in this repository | Original implementation for this Lab | Independently implemented C utility using real MariaDB, filesystem, PRNG, MD5 and ZIP operations. It is not an original binary or copied source file. |

## Target identity and domains

- Lab slug: crossfit
- Public brand: IronPulse Performance Club
- Public entry: http://gym.trytopwn.test/
- Internal account portal: http://ftp.trytopwn.test/
- Internal upload vhost: http://development-test.trytopwn.test/
- All target-local browser hostnames resolve to loopback inside the target. The account portal and development vhost use Apache local-only access rules.

## Components and versions

| Layer | Runtime / source | Notes |
|---|---|---|
| Base OS | Debian 12 Bookworm slim | Modernized runtime |
| HTTP | Apache 2.4 + PHP 8.2 | Independently authored business pages and routes |
| Database | MariaDB packaged for Bookworm | Real SQL storage for members, comments, reports, messages and FTP accounts |
| FTP | vsftpd with PAM-MySQL and explicit FTPS | Virtual accounts authenticate against the real ftphosting.accounts table |
| SSH | OpenSSH server | Real hank and root key authentication |
| Browser reviewer | Chromium + ChromeDriver + Selenium | Target-local browser under the unprivileged reviewbot account |
| Newsletter worker | PHP 8.2 + mikehaertl/php-shellcommand 1.6.0 | Exact vulnerable upstream package release |
| Root archive job | Independently compiled C utility | Reconstructs observed database, filesystem and ZIP behavior; not an original binary |
| CI attacker | Openwall John the Ripper Jumbo at the pinned commit above | CI-only SHA-512-crypt verification; not present in the target |

The exact PHP command library release is pinned in Composer. Release 1.6.0 is affected by CVE-2019-10774 (GHSA-c7fv-wv9f-cgjw): when `addArg($key, $value)` receives a non-null value, 1.6.0 escapes the value but concatenates `$key` without escaping. The newsletter worker passes the database-controlled email as `$key` and a boolean as the second positional `$value`; it does not pass the third `$escape` override. Upstream fix: commit `8d98d8536e05abafe76a491da87296d824939076` (release 1.6.1), which escapes the argument key. The E2E verifies the real installed package and execution path, not merely the declared version.

## Vulnerability and behavior boundaries

1. The public comment workflow stores the request User-Agent when a message is classified for security review. The local Chromium reviewer opens the report. The report template intentionally emits the stored User-Agent without HTML encoding.
2. The public site and internal account portal have a credentialed cross-origin trust relationship. The portal exposes a real session-bound CSRF token; a browser-originated request can create a virtual FTP account when the local reviewer visits the report.
3. The real vsftpd daemon authenticates virtual accounts through PAM-MySQL against the ftphosting.accounts table. Explicit FTPS is required. The created account is chrooted at /var/www and can write to the development directory. Uploaded PHP is made readable by Apache.
4. The development vhost is local-only. A file uploaded through FTPS is served and interpreted by Apache/PHP as www-data. The Web Flag is a TryToPwn teaching extension, stored as a protected file and not returned by a dedicated Flag endpoint.
5. The Ansible-style provisioning file contains a SHA-512-crypt password hash for hank. The ordinary account password is recoverable offline; the User Flag is a normal protected file in /home/hank.
6. The scheduled newsletter worker runs as isaac and invokes the genuine upstream php-shellcommand 1.6.0 library. Its second addArg call preserves the affected argument-construction call shape.
7. The root dbmsg utility is independently reconstructed from observed behavior. It seeds the C PRNG from wall-clock time, reads the real messages table, derives an MD5 filename, opens the resulting path with fopen, writes row fields, adds the file to a real ZIP archive and cleans up. The root cron invokes this binary; /var/local is the intended symlink boundary.

## Runtime confidentiality

- `SOURCE-LOCK.md` is not copied into the target image.
- `/opt/crossfit/scripts`, `/opt/crossfit/sql` and `/opt/crossfit/flags` are root-only.
- `/opt/crossfit/bot` is readable only by the unprivileged `reviewbot` service account.
- The E2E verifies these boundaries from both `www-data` and `hank`. SQL seed credentials, developer notes, bootstrap scripts, health-check scripts, reviewer source and flag seed files must not be readable by player identities.

## Deliberate Docker boundary

- One Linux Docker target contains Apache/PHP, MariaDB, vsftpd, OpenSSH, cron, Chromium review and the compiled archive utility.
- No privileged Docker mode, Docker socket, host mount, host D-Bus, nested virtualization, host namespace or container escape.
- The original proc hidepid mount is not recreated because it would require changing the container's proc mount policy. It is not needed for this Lab's attack path.
