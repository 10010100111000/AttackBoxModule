# IronPulse / CrossFit reconstruction source lock

## Reference evidence

- Reference machine: retired Linux machine, released 19 September 2020 and retired 20 March 2021.
- Primary technical evidence: https://0xdf.gitlab.io/2021/03/20/htb-crossfit.html
- Additional video walkthrough: https://www.youtube.com/watch?v=Z3Lj_YN0crc
- The public writeup documents the normal gym site, a local-only FTP account-management vhost, a local-only development vhost, explicit FTPS, a target-local administrator browser, the provisioning hash, the newsletter worker and the root-owned dbmsg archiver.
- The original application source and original dbmsg ELF were not located as redistributable source. The application routes and the archiver are independently reconstructed from observed behavior and published decompilation evidence. They are not represented as byte-for-byte original source.

## Target identity and domain policy

- Lab slug: crossfit
- Public brand: IronPulse Performance Club
- Public entry: http://gym.trytopwn.test/
- Internal account portal: http://ftp.trytopwn.test/
- Internal upload vhost: http://development-test.trytopwn.test/
- All target-local browser hostnames resolve to loopback inside the target. The FTP account portal and development vhost use Apache Require local.
- Player-facing pages and Challenge instructions use only the TryToPwn namespace. The original reference URL above is retained only as source provenance.

## Components and versions

| Layer | Runtime / source | Notes |
|---|---|---|
| Base OS | Debian 12 Bookworm slim | Deliberate modern runtime replacement for the original Debian 10-era host |
| HTTP | Apache 2.4 + PHP 8.2 | Independently authored PHP business pages and routes |
| Database | MariaDB packaged for Bookworm | Real local SQL storage for membership, comments, reports, messages and FTP accounts |
| FTP | vsftpd with PAM-MySQL and explicit FTPS | Virtual accounts are authenticated against the real ftphosting.accounts table |
| SSH | OpenSSH server | Real hank and root key authentication |
| Browser reviewer | Chromium + ChromeDriver + Selenium | Real target-local browser process under the unprivileged reviewbot account |
| Newsletter worker | PHP 8.2 + mikehaertl/php-shellcommand 1.6.0 | Exact vulnerable upstream package version, installed by Composer |
| Root archive job | Independently compiled C utility | Reconstructs the observed dbmsg database/file/ZIP behavior; not the original binary |

The original environment used older Debian, PHP, Apache, MariaDB, OpenSSH and browser builds. This reconstruction keeps the documented trust boundaries and the exact vulnerable PHP library release while clearly recording the modernized system packages.

## Vulnerability and behavior boundaries

1. The public comment workflow records the request User-Agent when a message is classified for security review. The target-local Chromium reviewer opens the corresponding report. The report template intentionally emits the stored User-Agent without HTML encoding.
2. The public gym origin reflects trytopwn.test subdomain Origins with credentials. The local-only account portal separately trusts the gym origin and uses a real PHP session-bound CSRF token. This is an independently authored reproduction of the documented cross-origin trust relationship, not a claim that the original portal source has been recovered.
3. The real vsftpd daemon authenticates virtual accounts through PAM-MySQL against the ftphosting.accounts table. The created account is chrooted at /var/www and can write to the development directory. Uploads are transferred over explicit FTPS and are made readable by the real Apache/PHP service.
4. The development vhost is local-only. A file uploaded through FTPS is served by Apache and interpreted by PHP as the actual www-data service identity. The Web Flag is a TryToPwn extension, not an original-machine Flag.
5. The Ansible-style provisioning file contains the documented SHA-512-crypt hash for hank. The ordinary account password can be recovered offline; the User Flag is a normal protected file in /home/hank.
6. The scheduled newsletter worker runs as isaac and invokes the genuine upstream mikehaertl/php-shellcommand 1.6.0 library. The second addArg call deliberately preserves the affected argument-construction call shape. Version 1.6.1 changes the argument escaping behavior; the Lab does not simulate the library or substitute a fake command runner.
7. The root dbmsg utility is independently reconstructed from the published decompilation. It seeds the C PRNG from wall-clock time, reads the real messages table, derives an MD5 filename, opens the resulting path with fopen, writes the row fields, adds the file to a real ZIP archive and cleans up. The root cron invokes this binary; the writable /var/local directory is the intended symlink boundary.

## License and reuse

- mikehaertl/php-shellcommand is MIT-licensed upstream code, installed at exact version 1.6.0 through Composer. Its upstream license is retained in the Composer vendor tree.
- The IronPulse business pages, styles, FTP portal and integration glue are independently authored for this Lab. No third-party page template, remote CDN, external font or remote image is required at runtime.
- The custom dbmsg implementation is new C source based on public reverse-engineering evidence. It is not redistributed as the original machine binary.

## Deliberate Docker boundary

- One Linux Docker target contains Apache/PHP, MariaDB, vsftpd, OpenSSH, cron, Chromium review and the compiled archive utility.
- No second target container, privileged Docker mode, Docker socket, host mount, host D-Bus, nested virtualization, host namespace or container escape.
- The original proc hidepid mount is not recreated because it would require changing the container's proc mount policy. It is not needed for the documented attack chain.
