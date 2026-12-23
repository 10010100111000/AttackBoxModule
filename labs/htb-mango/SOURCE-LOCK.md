# HTB Mango — Source Lock

## Reference identity

- Platform: Hack The Box
- Machine: Mango
- Creator: MrR3boot
- Release: 2019-10-26
- Retirement: 2020-04-18
- Original difficulty / OS: Medium / Linux
- Official page: https://www.hackthebox.com/machines/mango
- Primary technical reference: https://0xdf.gitlab.io/2020/04/18/htb-mango.html
- Independent cross-check: https://gingerbread.space/writeups/htb/mango/
- Additional independent reference: https://opsecbible.hackliberty.org/hacking/Medium/50.html
- MongoDB PHP extension release history: https://pecl.php.net/package/mongodb
- Ubuntu OpenJDK 11 transition: https://ubuntu.com/security/notices/USN-3949-1

## Confirmed original behavior

| Area | Original evidence | Reconstruction requirement |
|---|---|---|
| OS | Ubuntu 18.04.2 LTS; kernel 4.15.0-64-generic appears in independent SSH transcripts | Use an Ubuntu 18.04 root filesystem; do not replace the host with Debian or Alpine |
| SSH | OpenSSH 7.6p1 Ubuntu 4ubuntu0.3 on TCP/22 | Preserve password SSH for mango, deny SSH login to admin, allow root public-key login |
| HTTP | Apache 2.4.29 on TCP/80; the IP/default host returns 403 | Keep the default HTTP virtual host forbidden |
| HTTP virtual host | staging-order.mango.htb on TCP/80 serves a PHP login page | Use staging-order.mango.ttp for the equivalent TTP host; preserve the Host-based route |
| HTTPS | Apache 2.4.29 on TCP/443; default site title is Mango | Search Base is served over HTTPS, including when the staging host is used |
| TLS certificate | CN staging-order.mango.htb; organization Mango Prv Ltd.; email admin@mango.htb | Generate a local certificate with the corresponding .ttp names; the certificate remains a discovery clue |
| Search Base | Sparse Google-like page; Mango logo, search field, zero results, signed-in identity and Analytics link | Preserve the visible page and its zero-result behavior; do not invent a real search backend |
| Analytics | /analytics.php loads a Flexmonster-style pivot table with a table and chart; independent writeups treat it as a dead end | Keep the route and a local pivot-table-style demonstration; do not turn it into a new attack surface |
| Login application | PHP index.php accepts username and password fields and redirects successful logins to home.php | Keep the form, POST flow, 302 redirect and under-construction home page |
| Composer disclosure | /vendor/composer/installed.json is publicly reachable and identifies MongoDB dependencies | Keep the public Composer metadata path and a real MongoDB PHP library dependency |
| Database | MongoDB is the backend; the local mango user can inspect it through the Mongo shell | Run a real MongoDB daemon bound to loopback; seed the mango.users collection |
| NoSQL injection | PHP request arrays reach MongoDB query filters without operator rejection; $ne bypass and $regex extraction are independently documented | Pass submitted values to the MongoDB filter without coercing arrays to strings or removing query operators |
| Accounts | Database contains admin and mango accounts; recovered passwords are reused for local account access | Seed both accounts with stable challenge credentials; keep database passwords in plaintext as observed |
| SSH pivot | mango can SSH; admin exists locally but is not an SSH-allowed account; mango can switch to admin with the recovered password | Preserve AllowUsers mango root and the local su boundary |
| User flag | The original user flag is in admin's home directory | Put the TTP User Flag at /home/admin/user.txt with owner admin and mode 0600 |
| jjs | /usr/lib/jvm/java-11-openjdk-amd64/bin/jjs is owned by root:admin and has SUID+SGID mode 6754 | Keep the genuine OpenJDK 11 jjs binary, root:admin ownership and exact mode 6754 |
| admin identity | Public shell output records uid 4000000000(admin), gid 1001(admin) | Preserve UID 4000000000 and GID 1001; do not normalize this account to UID 1001 |
| Root path | admin can use jjs file-write behavior to write root's authorized_keys and obtain root access | Preserve the actual jjs launcher and root-owned SSH directory; no simulated privilege endpoint |

## Component versions and confidence

| Component | Reconstruction pin | Confidence |
|---|---|---|
| Ubuntu | 18.04 (Bionic), matching the observed 18.04.2 release family | Confirmed release family; exact rootfs package snapshot is not publicly available |
| Apache | 2.4.29 Ubuntu package family | Confirmed banner; exact Debian package revision is not established |
| OpenSSH | 7.6p1 Ubuntu package family | Confirmed banner; exact package revision is observed in one Nmap result |
| OpenJDK | OpenJDK 11; Bionic moved to OpenJDK 11 in April 2019 | Confirmed major version; exact patch release on the retired host is not established |
| PHP | PHP 7.2 on Bionic | PHP patch version is not shown by the inspected public evidence; the reconstruction must record its actual package version rather than claim an exact original patch |
| MongoDB server | Ubuntu Bionic MongoDB 3.6 package family | Backend is confirmed; exact server package revision is not shown in the inspected public evidence |
| PHP MongoDB extension | PECL mongodb 1.6.0 is available before the machine release (2019-09-09) | A compatible period release is selected; exact original extension version is not confirmed |
| Composer library | mongodb/mongodb 1.5.5 is selected for the PHP 7.2 / extension 1.6.0 reconstruction | Compatible reconstruction pin; original installed.json version was not reproduced in the inspected public writeups |

Do not silently describe reconstructed package revisions as original host facts. Runtime version output and the build's package inventory must be captured during validation.

## Service and Host behavior

- TCP/22: OpenSSH.
- TCP/80: default host returns 403; staging-order.mango.ttp serves the login application.
- TCP/443: Search Base is the default application; staging-order.mango.ttp also resolves to Search Base over TLS.
- The certificate's staging-order hostname is a real discovery clue. Do not remove the virtual-host distinction or add unrelated virtual hosts.
- MongoDB listens only on 127.0.0.1:27017 and is not exposed as a target port.
- No extra FTP, Telnet, database-management UI, or unrelated service is required.

## Teaching additions

- The original machine does not contain TryToPwn Flags. Three immutable TTP Flags are added at natural stage boundaries.
- The Web Flag is a training-only internal service reference stored on the admin user document and rendered on the existing authenticated home.php page. It is not represented as an original HTB flag.
- The User Flag is stored at /home/admin/user.txt.
- The Root Flag is stored at /root/root.txt.
- The three Flags are versioned in flags/releases/1.0.0.json and must match their Challenge Quiz answers exactly.
- The integrated Challenge must reach all three stages from a fresh target. Focused Challenges must also start from a fresh target and repeat the necessary preceding path.

## Reconstruction boundaries and unresolved evidence

1. The original PHP source for the staging application and Search Base is not publicly available in the inspected sources. Rebuild the observed behavior and page structure; do not claim byte-for-byte source identity.
2. The exact original PHP patch release, MongoDB server package revision, PHP extension version and Composer library version are not established by public writeups. Record the reconstructed runtime versions and keep this distinction visible.
3. The Analytics page is a documented dead end. Preserve its route, toolbar/table/chart appearance and local behavior, but do not add a new server-side analytics backend.
4. Do not use a fake MongoDB service, a hard-coded login bypass, or a test-only credential endpoint. Authentication must query the real local MongoDB collection.
5. Do not replace jjs with a script or a fake SUID executable. The final Root path must use the actual OpenJDK 11 jjs binary with the original ownership and permission boundary.

## G0 status

Reference identity, ports, virtual-host behavior, visible pages, MongoDB query mechanism, account pivot and jjs privilege boundary are established from independent public evidence. Exact original PHP/MongoDB package revisions and the original private application source remain unavailable; they are recorded as reconstruction variances rather than invented facts.

## Sources

- HTB official machine page: https://www.hackthebox.com/machines/mango
- 0xdf, HTB Mango: https://0xdf.gitlab.io/2020/04/18/htb-mango.html
- The Gingerbread House, Mango: https://gingerbread.space/writeups/htb/mango/
- OPSEC Bible, Mango: https://opsecbible.hackliberty.org/hacking/Medium/50.html
- PECL MongoDB extension release history: https://pecl.php.net/package/mongodb
- Ubuntu OpenJDK 11 security notice: https://ubuntu.com/security/notices/USN-3949-1
