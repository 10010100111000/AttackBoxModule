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
- MongoDB 4.0.12 original `local.startup_log` dump: https://github.com/ivanitlearning/CTF-Repos/blob/b5364388a861fc7457409d494a9d075d73e7867e/HTB/Mango/mongodb-local-db.txt
- Original Apache virtual-host configuration capture: https://github.com/ivanitlearning/CTF-Repos/blob/b5364388a861fc7457409d494a9d075d73e7867e/HTB/Mango/vhost-config.txt
- MongoDB 4.0.12 transcript and original PHP query: https://ivanitlearning.wordpress.com/2020/11/03/hackthebox-mango/
- OpenJDK 11.0.4 package evidence: https://lists.ubuntu.com/archives/foundations-bugs/2019-December/403992.html
- MongoDB PHP extension release history: https://pecl.php.net/package/mongodb

## Confirmed original behavior

| Area | Original evidence | Reconstruction requirement |
|---|---|---|
| OS | Ubuntu 18.04.2 LTS; kernel 4.15.0-64-generic appears in SSH transcripts | Use Ubuntu 18.04 root filesystem; do not replace with Debian or Alpine |
| SSH | OpenSSH 7.6p1 Ubuntu 4ubuntu0.3 on TCP/22; `AllowUsers mango root` | Preserve password SSH for mango, deny SSH login to admin, and permit root public-key login with `PermitRootLogin prohibit-password` |
| HTTP | Apache 2.4.29 on TCP/80; default vhost uses `/var/www/html` and returns 403; `staging-order.mango.htb` maps to `/var/www/staging` | Preserve the default 403 and the order-host route without exposing a new service |
| HTTP virtual host | staging-order.mango.htb on TCP/80 serves the PHP login page | Use staging-order.mango.ttp; preserve Host-based route |
| HTTPS | Apache 2.4.29 on TCP/443; default SSL vhost uses `/var/www/live` and the Apache certificate/key paths | Search Base is served over HTTPS for both the default host and staging-order host |
| TLS certificate | CN staging-order.mango.htb; organization Mango Prv Ltd.; email admin@mango.htb | Generate local certificate using corresponding .ttp names; certificate remains a discovery clue |
| Search Base | Sparse Google-like page; search returns zero results; most links are dead; Analytics is the only useful link | Preserve page and zero-result behavior; do not invent a search backend |
| Analytics | /analytics.php presents a Flexmonster-style pivot table and pie chart; its remote Connect/Open options are a dead end | Preserve this rabbit hole without adding an unrelated backend or attack path |
| Login application | 0xdf's public analysis shows the original PHP query uses `$users->find(array("username"=>$_POST['username'], "password"=>$_POST['password']))`; successful authentication redirects 302 to `/home.php` | Preserve the form POST and `find()` query. The private source does not expose the exact cursor iteration/session-selection loop; the reconstruction iterates the cursor and uses the last matching username as an explicit implementation choice |
| Composer disclosure | /vendor/composer/installed.json is publicly reachable and reveals MongoDB dependencies | Keep public Composer metadata path and a real MongoDB PHP library |
| Database | MongoDB Server and Shell 4.0.12; original startup log records `/etc/mongod.conf`, `127.0.0.1:27017`, journaling enabled, and `/var/log/mongodb/mongod.log` | Run genuine MongoDB 4.0.12 bound to loopback with the original config path, journal setting and log path; seed `mango.users` |
| NoSQL injection | Request arrays are used directly in MongoDB query filters; $ne bypass and $regex extraction are documented | Preserve nested operator values as BSON documents; do not coerce to strings or strip operators |
| Credentials | admin password is t9KcS3>!0B#2; mango password is h3mXK8RhU~f{]f5H | Use these exact publicly verified credentials, not arbitrary replacements |
| SSH pivot | mango can SSH; admin cannot SSH because AllowUsers is mango root; mango can su to admin | Preserve AllowUsers mango root and local su boundary |
| Mango home | A fresh home has standard shell files and .bash_history -> /dev/null; .dbshell and .mongorc.js can appear after the player uses the Mongo shell | Do not pre-seed interaction-generated files such as .dbshell or .mongorc.js |
| Admin home | admin UID 4000000000, GID 1001, shell /bin/sh; .bash_history -> /dev/null. Interactive jjs use can generate .jjs.history owned root:admin | Preserve UID/GID, /bin/sh, bash-history symlink and default skeleton; allow jjs to create its own history at runtime |
| User flag | Original user.txt is in /home/admin and mode 0400 in independent shell listing | Put TTP User Flag at /home/admin/user.txt, owner admin, mode 0400 |
| jjs | Original `/usr/lib/jvm/java-11-openjdk-amd64/bin/jjs` is 10,352 bytes, root:admin, mode 6754; mtime 2019-07-18 | Use genuine Bionic OpenJDK 11 jjs with root:admin ownership and mode 6754. The current reconstruction uses 11.0.19 (10,320 bytes); the original 10,352-byte binary remains a documented 32-byte variance |
| OpenJDK | Original jjs timestamp and size point to Ubuntu Bionic OpenJDK 11.0.4; Ubuntu published `11.0.4+11-1ubuntu2~18.04.3` for Bionic | Ubuntu USN-4083-1 records the original Bionic 11.0.4 JRE `.deb` as 37,392,372 bytes with MD5 `4cf6fd3655c3c3d5d6990d19c43a9bdf`. The recorded download URL and three additional official Ubuntu archive mirrors returned 404 during CI. The reconstruction therefore uses the available Bionic 11.0.19 package and records the 10,320-byte jjs variance |
| Root path | admin uses SUID jjs to write an attacker-controlled public key into `/root/.ssh/authorized_keys`, then authenticates as root over SSH | Preserve the real SUID jjs file-write boundary, root-owned SSH directory, `PermitRootLogin prohibit-password`, and external root public-key login; no simulated privilege endpoint |

## Component versions and confidence

| Component | Reconstruction pin | Confidence |
|---|---|---|
| Ubuntu | 18.04 Bionic | Confirmed release family; exact rootfs package snapshot unavailable |
| Apache | Ubuntu 2.4.29 package family | Confirmed banner; exact package revision not established |
| OpenSSH | Ubuntu 7.6p1 package family | Confirmed banner; exact package revision 4ubuntu0.3 appears in Nmap |
| OpenJDK | `11.0.19+7~us1-0ubuntu1~18.04.1` | Available Bionic package; genuine jjs binary is 10,320 bytes versus the original 10,352-byte evidence. Original 11.0.4 package metadata is recorded by Ubuntu, but the package file is not currently retrievable from checked official mirrors |
| PHP | PHP 7.2 on Bionic | PHP patch version not established by inspected public evidence; record actual installed package version |
| MongoDB server and shell | Official MongoDB Bionic 4.0 HTTPS package artifacts, version 4.0.12 | Original shell/server both report 4.0.12; Dockerfile downloads the two exact .deb files and verifies SHA256 before installation |
| PHP MongoDB extension | Prebuilt `mongodb.so`, PECL mongodb 1.6.0, PHP 7.2.24, PHP API 20170718, Ubuntu 18.04 amd64; checked into `build/php/ubuntu18.04-amd64/php7.2-api-20170718/` | Binary is SHA256-pinned and loaded at image build; no PECL compiler/toolchain runs in the image build |
| Composer library | mongodb/mongodb 1.5.1 and psr/log 1.1.0 reconstruction pins | Period-correct packages available before the machine release; exact original installed.json package versions are not confirmed |

MongoDB 4.0.12 server and shell are downloaded directly from the official HTTPS Bionic repository. The Dockerfile pins their SHA256 values: server `fc027075f993a4be55c18827c556ff790f82833a45c0a596990ee9101efd9587`, shell `305ab2a694e49e828bb9c5e1f547fbe67236ae8f41e1db5847c1209c73c1ca46`. The Ubuntu CA bundle is installed before either download; no unsigned MongoDB APT repository is configured.

Do not describe reconstructed package revisions as original host facts when the original package inventory is unavailable. MongoDB 4.0.12 is directly observed in the original shell/server transcript. Ubuntu USN-4083-1 retains the original Bionic OpenJDK 11.0.4 amd64 JRE package record: 37,392,372 bytes and MD5 `4cf6fd3655c3c3d5d6990d19c43a9bdf`. CI tested the notice URL plus archive.ubuntu.com, us-central1.gce.archive.ubuntu.com and us-east-2.ec2.archive.ubuntu.com; all returned 404. The reconstruction uses the available Bionic OpenJDK 11.0.19 package and explicitly records the 10,320-byte jjs binary versus the original 10,352-byte evidence. Ownership, mode and SUID/SGID behavior remain mandatory runtime checks.

## Service and Host behavior

- TCP/22: OpenSSH.
- TCP/80: default host returns 403; staging-order.mango.ttp serves the login application.
- TCP/443: Search Base is served for both the default host and staging-order.mango.ttp.
- MongoDB startup: `/etc/mongod.conf`, bind IP `127.0.0.1`, port `27017`, journal enabled, log `/var/log/mongodb/mongod.log`.
- The TLS certificate's staging-order hostname is a real discovery clue.
- MongoDB listens only on 127.0.0.1:27017 and is not exposed as a target port.
- No FTP, Telnet, database-management UI, or unrelated service is required.

## Teaching additions

- The original machine has no TryToPwn Flags. The three TTP Flags are explicit teaching additions.
- The Web Flag is stored as an internal service-reference field on the existing admin MongoDB user document and shown on the existing authenticated /home.php response after the NoSQL authentication bypass. This is a TryToPwn-only addition, not an original HTB field.
- The User Flag is stored at /home/admin/user.txt.
- The Root Flag is stored at /root/root.txt.
- The flags are versioned in flags/releases/1.0.0.json and must match Challenge Quiz answers exactly.
- The integrated Challenge starts from a fresh target and reaches all three boundaries. Focused stage Challenges also start from a fresh target and repeat their necessary preceding path.

## Reconstruction boundaries and unresolved evidence

1. The original PHP source for the staging application and Search Base is not publicly available in the inspected sources. 0xdf documents the `find()` query shape, but not the exact cursor iteration/session-selection loop. Rebuild observed behavior and page structure; do not claim byte-for-byte source identity.
2. MongoDB Server and Shell 4.0.12 are directly observed. Exact original PHP patch release, PHP extension version and Composer library set are not established by public writeups; record reconstruction pins without claiming they are original.
3. Analytics is a documented dead end. Preserve the visible pivot-table/chart route, but do not add a server-side analytics backend.
4. Do not use a fake MongoDB service, hard-coded login bypass, or test-only credential endpoint. Authentication must query the real local MongoDB collection.
5. Do not replace jjs with a script or fake SUID executable. The Root path must use the actual OpenJDK 11 jjs binary with the original ownership and permission boundary.
6. Do not add .dbshell or other visible files to mango's home; the original writeup describes it as empty.
7. Do not pre-create .jjs.history: it is a runtime artifact produced by interactive jjs and should be owned by root:admin as a result of the real SUID process.

## G3.5 implementation mapping (current, not yet PASS)

| Reference fact | Current implementation | Actual verification | Status |
|---|---|---|---|
| Ubuntu 18.04, Apache 2.4.29 family, PHP 7.2, MongoDB 4.0.12, OpenSSH 7.6p1 | Dockerfile; config/mongod.conf; config/sshd_config | Image build package inventory, process versions and service banners | Pending build |
| TCP/80 default host returns 403 | config/000-default.conf | tests/smoke.sh | Pending runtime |
| HTTP staging-order host shows login form | config/001-staging-order.conf; app/staging/index.php | tests/smoke.sh | Pending runtime |
| HTTPS default and staging-order hosts show Search Base | config/default-ssl.conf; app/searchbase/index.php | tests/smoke.sh | Pending runtime |
| Search Base returns zero results; Analytics is a spreadsheet/pie-chart dead end | app/searchbase/index.php; app/searchbase/analytics.php; app/searchbase/assets/searchbase.css | Browser/page inspection; tests/smoke.sh checks both routes | Pending runtime; Analytics is a local visual reconstruction, not the original Flexmonster library |
| Composer metadata publicly identifies MongoDB dependencies | app/staging/composer.json; Composer 2.2.24 build | tests/smoke.sh parses vendor/composer/installed.json and checks mongodb/mongodb 1.5.1 | Pending runtime |
| Login form uses request values directly in MongoDB filters | app/staging/index.php; database/seed.js; config/mongod.conf | `tests/nosqli-smoke.sh` checks broad `$ne`, deterministic admin-scoped `$regex` + `$ne` Web Flag access, and positive/negative password `$regex` behavior; no cursor-order assumption | Runtime pending |
| Login success redirects to home.php | app/staging/index.php; app/staging/home.php | tests/normal-business.sh | Pending runtime |
| Mango and admin credentials and password reuse | database/seed.js; Dockerfile | `tests/player-path.py` performs external regex enumeration, recovers both credentials, then uses the recovered mango password for SSH and admin password for su | Player-path test authored; runtime pending |
| mango SSH, admin denied SSH, admin available through local su | config/sshd_config; Dockerfile account creation | `tests/player-path.py` verifies external SSH as mango, su to admin, and direct SSH denial for admin | Player-path test authored; runtime pending |
| admin UID/GID and shell | Dockerfile | Docker workflow checks UID 4000000000, GID 1001 and /bin/sh | Pending build |
| User and Root file permissions | Dockerfile; flags/user.txt; flags/root.txt | Docker workflow checks mode 0400; later player-path Flag checks | Pending build; Flag path blocked |
| jjs is genuine OpenJDK 11 binary, root:admin, mode 6754 | Dockerfile; available Bionic OpenJDK 11.0.19 package | Docker workflow checks the 10,320-byte executable, package version, owner/group/mode, and SUID/SGID effective/real IDs; runtime pending | Pending runtime; exploit blocked |
| Root SSH through authorized_keys | config/sshd_config; tests/jjs-authorize-root.js; tests/player-path.py | External player-path test must use jjs as admin to write a generated public key to `/root/.ssh/authorized_keys`, then authenticate as root over SSH and read the Root Flag | Test authored; runtime pending |

- SUID/SGID acceptance is not inferred from the file mode alone. `tests/jjs-identity.js` launches `/usr/bin/id` from the actual Nashorn process and reports effective/real UID and GID; the Docker workflow runs the probe as `admin` and as a temporary `jjsprobe` account (UID/GID 2000, supplementary group admin). The admin probe requires `euid=0`, `ruid=4000000000`, `egid=1001`, `rgid=1001`; the isolated probe requires `euid=0`, `ruid=2000`, `egid=1001`, `rgid=2000`, directly distinguishing SUID from SGID. The temporary account is removed before the image is finalized. The external `tests/player-path.py` uses the real NoSQL regex oracle to enumerate usernames and extract passwords, SSHes as mango, supplies the admin password through a pseudo-terminal to `su`, and reads the User Flag. It then runs genuine SUID jjs as admin to append a test attacker's public key to `/root/.ssh/authorized_keys`, authenticates externally as root using the matching private key, and reads `/root/root.txt` through the root SSH session. It also verifies that direct SSH as admin is denied. This complete path test is authored but has not yet passed in Actions.

### Known reconstruction differences

- The original staging/Search Base PHP source is not public. Pages and routes are rebuilt from observed behavior; byte-for-byte source identity is not claimed.
- The Analytics page is a visual local reconstruction of the documented Flexmonster-style dead end. It does not load the original commercial Flexmonster library or reproduce its remote Connect/Open integration.
- The Web Flag is a TryToPwn-only service_reference field on the existing admin document, displayed on the authenticated home page. It is explicitly not an original HTB field.
- Composer 2.2.24 generates a newer installed.json wrapper than Composer 1. The public package disclosure is preserved, but the exact legacy metadata shape is a documented reconstruction difference.
- MongoDB 4.0.12 server/shell packages are pinned by SHA256. The original Bionic OpenJDK 11.0.4 package metadata is preserved, but its `.deb` is not retrievable from checked official mirrors; the current build uses Bionic 11.0.19 with a documented jjs size variance. Exact original PHP patch, PHP extension version, Composer package set and private application source remain unestablished.
- The external NoSQLi -> SSH -> su -> jjs -> root SSH player-path E2E is authored in `tests/player-path.py` and wired into the Mango workflow. The harness generates a one-time Ed25519 key pair, copies only the public key into the target, and requires jjs to install it into root's `authorized_keys`; the private key stays on the runner and is used for the external root SSH assertion. The test has not yet passed. G3.5 remains BLOCKED until Docker build, health, normal-business smoke, HTTP/HTTPS page review and the complete player-path test pass.


## G0 status

Reference identity, ports, virtual-host behavior, visible pages, MongoDB 4.0.12 query mechanism, recovered credentials and account pivot are source-verified. The original jjs metadata and Bionic OpenJDK 11.0.4 package record are source-verified; the current reconstruction uses 11.0.19 with an explicit 32-byte jjs size variance. Exact original PHP patch, PHP extension version, Composer package set and private application source remain unavailable.

## Sources

- HTB official machine page: https://www.hackthebox.com/machines/mango
- 0xdf, HTB Mango: https://0xdf.gitlab.io/2020/04/18/htb-mango.html
- The Gingerbread House, Mango: https://gingerbread.space/writeups/htb/mango/
- OPSEC Bible, Mango: https://opsecbible.hackliberty.org/hacking/Medium/50.html
- Ubuntu OpenJDK 11 package record: https://lists.ubuntu.com/archives/foundations-bugs/2019-December/403992.html
- Ubuntu OpenJDK 11.0.4 Bionic package record: https://ubuntu.com/security/notices/USN-4083-1
- MongoDB 4.0.12 original host transcript: https://ivanitlearning.wordpress.com/2020/11/03/hackthebox-mango/
## Latest CI observations (2026-12-24)

- Mango build #121 (`51570033463`) completed with failure at the 20-minute step timeout. The final Dockerfile RUN step completed successfully; BuildKit then spent 1,146.7 seconds exporting image layers and the timeout wrapper cancelled the build before the image exporter completed. No container was started, so health, HTTP/HTTPS, normal login, NoSQLi and player-path checks were skipped. This is an image-export timeout, not a failing Dockerfile RUN assertion.
- Workflow run #122 (`51600511201`) failed before creating a job after the image-size diagnostic was added as an inline YAML scalar containing a colon. The diagnostic is now a block scalar.
- Mango build #123 (`51600589691`) failed after BuildKit spent 2,057.4 seconds exporting layers; the 35-minute timeout cancelled the export with `context canceled` and exit code 124. All Dockerfile RUN steps had completed; no container was started.
- Static review found the NoSQL smoke test referenced `$regex` through an unset shell variable under `set -u`; the request key now escapes `# HTB Mango — Source Lock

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
- MongoDB 4.0.12 original `local.startup_log` dump: https://github.com/ivanitlearning/CTF-Repos/blob/b5364388a861fc7457409d494a9d075d73e7867e/HTB/Mango/mongodb-local-db.txt
- Original Apache virtual-host configuration capture: https://github.com/ivanitlearning/CTF-Repos/blob/b5364388a861fc7457409d494a9d075d73e7867e/HTB/Mango/vhost-config.txt
- MongoDB 4.0.12 transcript and original PHP query: https://ivanitlearning.wordpress.com/2020/11/03/hackthebox-mango/
- OpenJDK 11.0.4 package evidence: https://lists.ubuntu.com/archives/foundations-bugs/2019-December/403992.html
- MongoDB PHP extension release history: https://pecl.php.net/package/mongodb

## Confirmed original behavior

| Area | Original evidence | Reconstruction requirement |
|---|---|---|
| OS | Ubuntu 18.04.2 LTS; kernel 4.15.0-64-generic appears in SSH transcripts | Use Ubuntu 18.04 root filesystem; do not replace with Debian or Alpine |
| SSH | OpenSSH 7.6p1 Ubuntu 4ubuntu0.3 on TCP/22; `AllowUsers mango root` | Preserve password SSH for mango, deny SSH login to admin, and permit root public-key login with `PermitRootLogin prohibit-password` |
| HTTP | Apache 2.4.29 on TCP/80; default vhost uses `/var/www/html` and returns 403; `staging-order.mango.htb` maps to `/var/www/staging` | Preserve the default 403 and the order-host route without exposing a new service |
| HTTP virtual host | staging-order.mango.htb on TCP/80 serves the PHP login page | Use staging-order.mango.ttp; preserve Host-based route |
| HTTPS | Apache 2.4.29 on TCP/443; default SSL vhost uses `/var/www/live` and the Apache certificate/key paths | Search Base is served over HTTPS for both the default host and staging-order host |
| TLS certificate | CN staging-order.mango.htb; organization Mango Prv Ltd.; email admin@mango.htb | Generate local certificate using corresponding .ttp names; certificate remains a discovery clue |
| Search Base | Sparse Google-like page; search returns zero results; most links are dead; Analytics is the only useful link | Preserve page and zero-result behavior; do not invent a search backend |
| Analytics | /analytics.php presents a Flexmonster-style pivot table and pie chart; its remote Connect/Open options are a dead end | Preserve this rabbit hole without adding an unrelated backend or attack path |
| Login application | 0xdf's public analysis shows the original PHP query uses `$users->find(array("username"=>$_POST['username'], "password"=>$_POST['password']))`; successful authentication redirects 302 to `/home.php` | Preserve the form POST and `find()` query. The private source does not expose the exact cursor iteration/session-selection loop; the reconstruction iterates the cursor and uses the last matching username as an explicit implementation choice |
| Composer disclosure | /vendor/composer/installed.json is publicly reachable and reveals MongoDB dependencies | Keep public Composer metadata path and a real MongoDB PHP library |
| Database | MongoDB Server and Shell 4.0.12; original startup log records `/etc/mongod.conf`, `127.0.0.1:27017`, journaling enabled, and `/var/log/mongodb/mongod.log` | Run genuine MongoDB 4.0.12 bound to loopback with the original config path, journal setting and log path; seed `mango.users` |
| NoSQL injection | Request arrays are used directly in MongoDB query filters; $ne bypass and $regex extraction are documented | Preserve nested operator values as BSON documents; do not coerce to strings or strip operators |
| Credentials | admin password is t9KcS3>!0B#2; mango password is h3mXK8RhU~f{]f5H | Use these exact publicly verified credentials, not arbitrary replacements |
| SSH pivot | mango can SSH; admin cannot SSH because AllowUsers is mango root; mango can su to admin | Preserve AllowUsers mango root and local su boundary |
| Mango home | A fresh home has standard shell files and .bash_history -> /dev/null; .dbshell and .mongorc.js can appear after the player uses the Mongo shell | Do not pre-seed interaction-generated files such as .dbshell or .mongorc.js |
| Admin home | admin UID 4000000000, GID 1001, shell /bin/sh; .bash_history -> /dev/null. Interactive jjs use can generate .jjs.history owned root:admin | Preserve UID/GID, /bin/sh, bash-history symlink and default skeleton; allow jjs to create its own history at runtime |
| User flag | Original user.txt is in /home/admin and mode 0400 in independent shell listing | Put TTP User Flag at /home/admin/user.txt, owner admin, mode 0400 |
| jjs | Original `/usr/lib/jvm/java-11-openjdk-amd64/bin/jjs` is 10,352 bytes, root:admin, mode 6754; mtime 2019-07-18 | Use genuine Bionic OpenJDK 11 jjs with root:admin ownership and mode 6754. The current reconstruction uses 11.0.19 (10,320 bytes); the original 10,352-byte binary remains a documented 32-byte variance |
| OpenJDK | Original jjs timestamp and size point to Ubuntu Bionic OpenJDK 11.0.4; Ubuntu published `11.0.4+11-1ubuntu2~18.04.3` for Bionic | Ubuntu USN-4083-1 records the original Bionic 11.0.4 JRE `.deb` as 37,392,372 bytes with MD5 `4cf6fd3655c3c3d5d6990d19c43a9bdf`. The recorded download URL and three additional official Ubuntu archive mirrors returned 404 during CI. The reconstruction therefore uses the available Bionic 11.0.19 package and records the 10,320-byte jjs variance |
| Root path | admin uses SUID jjs to write an attacker-controlled public key into `/root/.ssh/authorized_keys`, then authenticates as root over SSH | Preserve the real SUID jjs file-write boundary, root-owned SSH directory, `PermitRootLogin prohibit-password`, and external root public-key login; no simulated privilege endpoint |

## Component versions and confidence

| Component | Reconstruction pin | Confidence |
|---|---|---|
| Ubuntu | 18.04 Bionic | Confirmed release family; exact rootfs package snapshot unavailable |
| Apache | Ubuntu 2.4.29 package family | Confirmed banner; exact package revision not established |
| OpenSSH | Ubuntu 7.6p1 package family | Confirmed banner; exact package revision 4ubuntu0.3 appears in Nmap |
| OpenJDK | `11.0.19+7~us1-0ubuntu1~18.04.1` | Available Bionic package; genuine jjs binary is 10,320 bytes versus the original 10,352-byte evidence. Original 11.0.4 package metadata is recorded by Ubuntu, but the package file is not currently retrievable from checked official mirrors |
| PHP | PHP 7.2 on Bionic | PHP patch version not established by inspected public evidence; record actual installed package version |
| MongoDB server and shell | Official MongoDB Bionic 4.0 HTTPS package artifacts, version 4.0.12 | Original shell/server both report 4.0.12; Dockerfile downloads the two exact .deb files and verifies SHA256 before installation |
| PHP MongoDB extension | Prebuilt `mongodb.so`, PECL mongodb 1.6.0, PHP 7.2.24, PHP API 20170718, Ubuntu 18.04 amd64; checked into `build/php/ubuntu18.04-amd64/php7.2-api-20170718/` | Binary is SHA256-pinned and loaded at image build; no PECL compiler/toolchain runs in the image build |
| Composer library | mongodb/mongodb 1.5.1 and psr/log 1.1.0 reconstruction pins | Period-correct packages available before the machine release; exact original installed.json package versions are not confirmed |

MongoDB 4.0.12 server and shell are downloaded directly from the official HTTPS Bionic repository. The Dockerfile pins their SHA256 values: server `fc027075f993a4be55c18827c556ff790f82833a45c0a596990ee9101efd9587`, shell `305ab2a694e49e828bb9c5e1f547fbe67236ae8f41e1db5847c1209c73c1ca46`. The Ubuntu CA bundle is installed before either download; no unsigned MongoDB APT repository is configured.

Do not describe reconstructed package revisions as original host facts when the original package inventory is unavailable. MongoDB 4.0.12 is directly observed in the original shell/server transcript. Ubuntu USN-4083-1 retains the original Bionic OpenJDK 11.0.4 amd64 JRE package record: 37,392,372 bytes and MD5 `4cf6fd3655c3c3d5d6990d19c43a9bdf`. CI tested the notice URL plus archive.ubuntu.com, us-central1.gce.archive.ubuntu.com and us-east-2.ec2.archive.ubuntu.com; all returned 404. The reconstruction uses the available Bionic OpenJDK 11.0.19 package and explicitly records the 10,320-byte jjs binary versus the original 10,352-byte evidence. Ownership, mode and SUID/SGID behavior remain mandatory runtime checks.

## Service and Host behavior

- TCP/22: OpenSSH.
- TCP/80: default host returns 403; staging-order.mango.ttp serves the login application.
- TCP/443: Search Base is served for both the default host and staging-order.mango.ttp.
- MongoDB startup: `/etc/mongod.conf`, bind IP `127.0.0.1`, port `27017`, journal enabled, log `/var/log/mongodb/mongod.log`.
- The TLS certificate's staging-order hostname is a real discovery clue.
- MongoDB listens only on 127.0.0.1:27017 and is not exposed as a target port.
- No FTP, Telnet, database-management UI, or unrelated service is required.

## Teaching additions

- The original machine has no TryToPwn Flags. The three TTP Flags are explicit teaching additions.
- The Web Flag is stored as an internal service-reference field on the existing admin MongoDB user document and shown on the existing authenticated /home.php response after the NoSQL authentication bypass. This is a TryToPwn-only addition, not an original HTB field.
- The User Flag is stored at /home/admin/user.txt.
- The Root Flag is stored at /root/root.txt.
- The flags are versioned in flags/releases/1.0.0.json and must match Challenge Quiz answers exactly.
- The integrated Challenge starts from a fresh target and reaches all three boundaries. Focused stage Challenges also start from a fresh target and repeat their necessary preceding path.

## Reconstruction boundaries and unresolved evidence

1. The original PHP source for the staging application and Search Base is not publicly available in the inspected sources. 0xdf documents the `find()` query shape, but not the exact cursor iteration/session-selection loop. Rebuild observed behavior and page structure; do not claim byte-for-byte source identity.
2. MongoDB Server and Shell 4.0.12 are directly observed. Exact original PHP patch release, PHP extension version and Composer library set are not established by public writeups; record reconstruction pins without claiming they are original.
3. Analytics is a documented dead end. Preserve the visible pivot-table/chart route, but do not add a server-side analytics backend.
4. Do not use a fake MongoDB service, hard-coded login bypass, or test-only credential endpoint. Authentication must query the real local MongoDB collection.
5. Do not replace jjs with a script or fake SUID executable. The Root path must use the actual OpenJDK 11 jjs binary with the original ownership and permission boundary.
6. Do not add .dbshell or other visible files to mango's home; the original writeup describes it as empty.
7. Do not pre-create .jjs.history: it is a runtime artifact produced by interactive jjs and should be owned by root:admin as a result of the real SUID process.

## G3.5 implementation mapping (current, not yet PASS)

| Reference fact | Current implementation | Actual verification | Status |
|---|---|---|---|
| Ubuntu 18.04, Apache 2.4.29 family, PHP 7.2, MongoDB 4.0.12, OpenSSH 7.6p1 | Dockerfile; config/mongod.conf; config/sshd_config | Image build package inventory, process versions and service banners | Pending build |
| TCP/80 default host returns 403 | config/000-default.conf | tests/smoke.sh | Pending runtime |
| HTTP staging-order host shows login form | config/001-staging-order.conf; app/staging/index.php | tests/smoke.sh | Pending runtime |
| HTTPS default and staging-order hosts show Search Base | config/default-ssl.conf; app/searchbase/index.php | tests/smoke.sh | Pending runtime |
| Search Base returns zero results; Analytics is a spreadsheet/pie-chart dead end | app/searchbase/index.php; app/searchbase/analytics.php; app/searchbase/assets/searchbase.css | Browser/page inspection; tests/smoke.sh checks both routes | Pending runtime; Analytics is a local visual reconstruction, not the original Flexmonster library |
| Composer metadata publicly identifies MongoDB dependencies | app/staging/composer.json; Composer 2.2.24 build | tests/smoke.sh parses vendor/composer/installed.json and checks mongodb/mongodb 1.5.1 | Pending runtime |
| Login form uses request values directly in MongoDB filters | app/staging/index.php; database/seed.js; config/mongod.conf | `tests/nosqli-smoke.sh` checks broad `$ne`, deterministic admin-scoped `$regex` + `$ne` Web Flag access, and positive/negative password `$regex` behavior; no cursor-order assumption | Runtime pending |
| Login success redirects to home.php | app/staging/index.php; app/staging/home.php | tests/normal-business.sh | Pending runtime |
| Mango and admin credentials and password reuse | database/seed.js; Dockerfile | `tests/player-path.py` performs external regex enumeration, recovers both credentials, then uses the recovered mango password for SSH and admin password for su | Player-path test authored; runtime pending |
| mango SSH, admin denied SSH, admin available through local su | config/sshd_config; Dockerfile account creation | `tests/player-path.py` verifies external SSH as mango, su to admin, and direct SSH denial for admin | Player-path test authored; runtime pending |
| admin UID/GID and shell | Dockerfile | Docker workflow checks UID 4000000000, GID 1001 and /bin/sh | Pending build |
| User and Root file permissions | Dockerfile; flags/user.txt; flags/root.txt | Docker workflow checks mode 0400; later player-path Flag checks | Pending build; Flag path blocked |
| jjs is genuine OpenJDK 11 binary, root:admin, mode 6754 | Dockerfile; available Bionic OpenJDK 11.0.19 package | Docker workflow checks the 10,320-byte executable, package version, owner/group/mode, and SUID/SGID effective/real IDs; runtime pending | Pending runtime; exploit blocked |
| Root SSH through authorized_keys | config/sshd_config; tests/jjs-authorize-root.js; tests/player-path.py | External player-path test must use jjs as admin to write a generated public key to `/root/.ssh/authorized_keys`, then authenticate as root over SSH and read the Root Flag | Test authored; runtime pending |

- SUID/SGID acceptance is not inferred from the file mode alone. `tests/jjs-identity.js` launches `/usr/bin/id` from the actual Nashorn process and reports effective/real UID and GID; the Docker workflow runs the probe as `admin` and as a temporary `jjsprobe` account (UID/GID 2000, supplementary group admin). The admin probe requires `euid=0`, `ruid=4000000000`, `egid=1001`, `rgid=1001`; the isolated probe requires `euid=0`, `ruid=2000`, `egid=1001`, `rgid=2000`, directly distinguishing SUID from SGID. The temporary account is removed before the image is finalized. The external `tests/player-path.py` uses the real NoSQL regex oracle to enumerate usernames and extract passwords, SSHes as mango, supplies the admin password through a pseudo-terminal to `su`, and reads the User Flag. It then runs genuine SUID jjs as admin to append a test attacker's public key to `/root/.ssh/authorized_keys`, authenticates externally as root using the matching private key, and reads `/root/root.txt` through the root SSH session. It also verifies that direct SSH as admin is denied. This complete path test is authored but has not yet passed in Actions.

### Known reconstruction differences

- The original staging/Search Base PHP source is not public. Pages and routes are rebuilt from observed behavior; byte-for-byte source identity is not claimed.
- The Analytics page is a visual local reconstruction of the documented Flexmonster-style dead end. It does not load the original commercial Flexmonster library or reproduce its remote Connect/Open integration.
- The Web Flag is a TryToPwn-only service_reference field on the existing admin document, displayed on the authenticated home page. It is explicitly not an original HTB field.
- Composer 2.2.24 generates a newer installed.json wrapper than Composer 1. The public package disclosure is preserved, but the exact legacy metadata shape is a documented reconstruction difference.
- MongoDB 4.0.12 server/shell packages are pinned by SHA256. The original Bionic OpenJDK 11.0.4 package metadata is preserved, but its `.deb` is not retrievable from checked official mirrors; the current build uses Bionic 11.0.19 with a documented jjs size variance. Exact original PHP patch, PHP extension version, Composer package set and private application source remain unestablished.
- The external NoSQLi -> SSH -> su -> jjs -> root SSH player-path E2E is authored in `tests/player-path.py` and wired into the Mango workflow. The harness generates a one-time Ed25519 key pair, copies only the public key into the target, and requires jjs to install it into root's `authorized_keys`; the private key stays on the runner and is used for the external root SSH assertion. The test has not yet passed. G3.5 remains BLOCKED until Docker build, health, normal-business smoke, HTTP/HTTPS page review and the complete player-path test pass.


## G0 status

Reference identity, ports, virtual-host behavior, visible pages, MongoDB 4.0.12 query mechanism, recovered credentials and account pivot are source-verified. The original jjs metadata and Bionic OpenJDK 11.0.4 package record are source-verified; the current reconstruction uses 11.0.19 with an explicit 32-byte jjs size variance. Exact original PHP patch, PHP extension version, Composer package set and private application source remain unavailable.

## Sources

- HTB official machine page: https://www.hackthebox.com/machines/mango
- 0xdf, HTB Mango: https://0xdf.gitlab.io/2020/04/18/htb-mango.html
- The Gingerbread House, Mango: https://gingerbread.space/writeups/htb/mango/
- OPSEC Bible, Mango: https://opsecbible.hackliberty.org/hacking/Medium/50.html
- Ubuntu OpenJDK 11 package record: https://lists.ubuntu.com/archives/foundations-bugs/2019-December/403992.html
- Ubuntu OpenJDK 11.0.4 Bionic package record: https://ubuntu.com/security/notices/USN-4083-1
- MongoDB 4.0.12 original host transcript: https://ivanitlearning.wordpress.com/2020/11/03/hackthebox-mango/
## Latest CI observations (2026-12-24)

- Mango build #121 (`51570033463`) completed with failure at the 20-minute step timeout. The final Dockerfile RUN step completed successfully; BuildKit then spent 1,146.7 seconds exporting image layers and the timeout wrapper cancelled the build before the image exporter completed. No container was started, so health, HTTP/HTTPS, normal login, NoSQLi and player-path checks were skipped. This is an image-export timeout, not a failing Dockerfile RUN assertion.
- Workflow run #122 (`51600511201`) failed before creating a job after the image-size diagnostic was added as an inline YAML scalar containing a colon. The diagnostic is now a block scalar.
- Mango build #123 (`51600589691`) failed after BuildKit spent 2,057.4 seconds exporting layers; the 35-minute timeout cancelled the export with `context canceled` and exit code 124. All Dockerfile RUN steps had completed; no container was started.
 directly. `bash -n` passed after the correction. Build #124 (`51600937661`) is still reported in progress at `Build Mango image`; its last GitHub job update is stale, and no runtime steps have started.
- Web curriculum consistency #3791 (`51600937641`) passed for corrected NoSQL smoke-test commit `ea3ca3f5f8b5f3f8b343fd1ae8515c039e2d63a6`.
- Workflow commit `b526d66f50c3c165ec8296c5e25686136f468f55` queues build #125 (`51611644885`) with Buildx Docker export using gzip level 1, a 45-minute build timeout, a 60-minute job timeout, and runner storage diagnostics. It is queued behind #124; no image or runtime pass is claimed.
