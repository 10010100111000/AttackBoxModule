# IronPulse / CrossFit source lock

## Research and reconstruction boundary

This Lab is an independent behavior-focused reconstruction based on public technical observations recorded during development. No original machine image, proprietary application source, private repository, or original player-facing hostname is redistributed. The gym site, FTP account portal, local development virtual host and C archive utility are independently implemented from the observed behavior; they are not represented as byte-for-byte copies of another system.

External reference URLs are intentionally excluded from the shipped Lab and all player-facing material. The original environment's hostname is not used in target configuration, browser navigation, redirects, certificates, Challenge text or runtime tests.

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

The exact PHP command library release is pinned in Composer. Release 1.6.0 is affected by CVE-2019-10774 (GHSA-c7fv-wv9f-cgjw): when `addArg($key, $value)` receives a non-null value, 1.6.0 escapes the value but concatenates `$key` without escaping. The newsletter worker passes the database-controlled email as `$key` and a boolean as the second positional `$value`; it does not pass the third `$escape` override. Upstream fix: commit `8d98d8536e05abafe76a491da87296d824939076` (release 1.6.1), which escapes the argument key. The E2E must verify the real installed package and execution path, not merely the declared version.

## Vulnerability and behavior boundaries

1. The public comment workflow stores the request User-Agent when a message is classified for security review. The local Chromium reviewer opens the report. The report template intentionally emits the stored User-Agent without HTML encoding.
2. The public site and internal account portal have a credentialed cross-origin trust relationship. The portal exposes a real session-bound CSRF token; a browser-originated request can create a virtual FTP account when the local reviewer visits the report.
3. The real vsftpd daemon authenticates virtual accounts through PAM-MySQL against the ftphosting.accounts table. Explicit FTPS is required. The created account is chrooted at /var/www and can write to the development directory. Uploaded PHP is made readable by Apache.
4. The development vhost is local-only. A file uploaded through FTPS is served and interpreted by Apache/PHP as www-data. The Web Flag is a TryToPwn teaching extension, stored as a protected file and not returned by a dedicated Flag endpoint.
5. The Ansible-style provisioning file contains a SHA-512-crypt password hash for hank. The ordinary account password is recoverable offline; the User Flag is a normal protected file in /home/hank.
6. The scheduled newsletter worker runs as isaac and invokes the genuine upstream php-shellcommand 1.6.0 library. Its second addArg call preserves the affected argument-construction call shape.
7. The root dbmsg utility is independently reconstructed from observed behavior. It seeds the C PRNG from wall-clock time, reads the real messages table, derives an MD5 filename, opens the resulting path with fopen, writes row fields, adds the file to a real ZIP archive and cleans up. The root cron invokes this binary; /var/local is the intended symlink boundary.

## Deliberate Docker boundary

- One Linux Docker target contains Apache/PHP, MariaDB, vsftpd, OpenSSH, cron, Chromium review and the compiled archive utility.
- No privileged Docker mode, Docker socket, host mount, host D-Bus, nested virtualization, host namespace or container escape.
- The original proc hidepid mount is not recreated because it would require changing the container's proc mount policy. It is not needed for this Lab's attack path.
