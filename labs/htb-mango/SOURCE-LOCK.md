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
- Independent original `mango.users` document dump with both ObjectIds: https://github.com/yannstud/HackTheBox/blob/e0cf0881de412eb0d12f8bf174026027b13f61c0/mango/writeup
- Independent admin document dump: https://github.com/sdbuchanan/HtB-Writeups-Retired/blob/309e466f4ee22c6b441e6f435527b30baab85b53/mango/README.md
- Original Flexmonster host-alias discovery (`mango.htb.codepen.io`) and Elasticsearch clue: https://github.com/0xPThree/0xpthree.github.io/blob/915bcf2c08f079694e2eff56e1b0fc9d4dbe75eb/posts/2019-11-14-htb-writeup-mango/2019-11-14-htb-writeup-mango.qmd
- Original Mango Analytics screenshot: https://0xdfimages.gitlab.io/img/1572119554875.png
- Kauffman Index 2015 Metro Trends report (BDS/BEA Startup Density): https://www.kauffman.org/wp-content/uploads/2019/09/kauffman_index_startup_activity_metro_trends_2015.pdf
- Kauffman Index 2017 Metro Trends report (documents the later per-1,000-employer-business denominator): https://www.kauffman.org/wp-content/uploads/2019/09/2017_Kauffman_Index_Startup_Activity_Metro_Report_Final.pdf
- OpenJDK 11.0.4 package evidence: https://lists.ubuntu.com/archives/foundations-bugs/2019-December/403992.html
- MongoDB PHP extension release history: https://pecl.php.net/package/mongodb

## Confirmed original behavior

| Area | Original evidence | Reconstruction requirement |
|---|---|---|
| OS | Ubuntu 18.04.2 LTS; kernel 4.15.0-64-generic appears in SSH transcripts | Use Ubuntu 18.04 root filesystem; do not replace with Debian or Alpine |
| SSH | OpenSSH 7.6p1 Ubuntu 4ubuntu0.3 on TCP/22; `AllowUsers mango root` | Preserve password SSH for mango, deny SSH login to admin, and permit root public-key login with `PermitRootLogin prohibit-password` |
| HTTP | Apache 2.4.29 on TCP/80; default vhost uses `/var/www/html` and returns 403; `staging-order.mango.htb` maps to `/var/www/staging` | Preserve the default 403 and the order-host route without exposing a new service |
| HTTP virtual host | staging-order.mango.htb on TCP/80 serves the PHP login page | Use order.ttp; preserve Host-based route |
| HTTPS | Apache 2.4.29 on TCP/443; default SSL vhost uses `/var/www/live` and the Apache certificate/key paths | Search Base is served over HTTPS for both the default host and staging-order host |
| TLS certificate | CN staging-order.mango.htb; organization Mango Prv Ltd.; email admin@mango.htb | Generate local certificate using corresponding .ttp names; certificate remains a discovery clue |
| Search Base | Sparse Google-like page; search returns zero results; most links are dead; Analytics is the only useful link | Preserve page and zero-result behavior; do not invent a search backend |
| Analytics | The original /analytics.php presents a Flexmonster pivot grid and pie chart. The 0xdf screenshot provides the visual reference: `STATES`/`CITY` rows, `YEAR` columns and a 1978 pie chart. The 0xPThree writeup's `codepen.key` and `mango.htb.codepen.io` are historical implementation clues only | TTP replaces the licensed third-party runtime with local HTML table, CSS and Canvas chart code. Serve the page through the short `m.ttp` HTTPS alias. Keep the screenshot-backed partial data only; do not reproduce the CodePen license flow or add external runtime dependencies |
| Login application | Ivan's target-host transcript exposes `require 'vendor/autoload.php'`, `new MongoDB\\Client("mongodb://localhost:27017")`, `$client->mango->users`, the raw `find(array("username"=>$_POST['username'],"password"=>$_POST['password']))` query, and `foreach($user as $obj)` assigning `$_SESSION['username'] = $obj['username']` before `header('location: home.php')` | Preserve raw POST values, native cursor iteration, BSONDocument array access, session assignment inside the loop, and the relative redirect. The remaining source and request guard are not publicly exposed; the reconstruction retains a POST-method guard |
| Composer disclosure | `/vendor/composer/installed.json` is publicly reachable; the target scan records adapter source reference `93b81ebef1b3a4d3ceb72f13a35057fe08a5048f` | Keep the public Composer metadata path and pin `alcaeus/mongo-php-adapter` 1.1.9, `mongodb/mongodb` 1.5.1, and `psr/log` 1.1.0; verify release commit references during image build |
| Database | MongoDB Server and Shell 4.0.12; original startup log records `/etc/mongod.conf`, `127.0.0.1:27017`, journaling enabled, and `/var/log/mongodb/mongod.log` | Run genuine MongoDB 4.0.12 bound to loopback with the original config path, journal setting and log path; seed `mango.users` |
| User documents | Public `db.users.find()` output shows exactly two original documents: admin `_id` `5d8e25334f3bf1432628927b`, mango `_id` `5d8e25364f3bf1432628927c`; each has only `username` and `password` | Seed the exact ObjectIds and original fields. The admin `service_reference` field is the sole TTP teaching addition; do not add email fields or a custom index |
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
| Composer library | `alcaeus/mongo-php-adapter` 1.1.9, `mongodb/mongodb` 1.5.1, and `psr/log` 1.1.0 | Adapter 1.1.9 is directly confirmed by the target's installed.json source reference `93b81ebef1b3a4d3ceb72f13a35057fe08a5048f`, which resolves to its 1.1.9 release tag. The other two are period-correct reconstruction pins, not confirmed original package versions |

MongoDB 4.0.12 server and shell are downloaded directly from the official HTTPS Bionic repository. The Dockerfile pins their SHA256 values: server `fc027075f993a4be55c18827c556ff790f82833a45c0a596990ee9101efd9587`, shell `305ab2a694e49e828bb9c5e1f547fbe67236ae8f41e1db5847c1209c73c1ca46`. The Ubuntu CA bundle is installed before either download; no unsigned MongoDB APT repository is configured.

Do not describe reconstructed package revisions as original host facts when the original package inventory is unavailable. MongoDB 4.0.12 is directly observed in the original shell/server transcript. Ubuntu USN-4083-1 retains the original Bionic OpenJDK 11.0.4 amd64 JRE package record: 37,392,372 bytes and MD5 `4cf6fd3655c3c3d5d6990d19c43a9bdf`. CI tested the notice URL plus archive.ubuntu.com, us-central1.gce.archive.ubuntu.com and us-east-2.ec2.archive.ubuntu.com; all returned 404. The reconstruction uses the available Bionic OpenJDK 11.0.19 package and explicitly records the 10,320-byte jjs binary versus the original 10,352-byte evidence. Ownership, mode and SUID/SGID behavior remain mandatory runtime checks.

## Service and Host behavior

- TCP/22: OpenSSH.
- TCP/80: default host returns 403; order.ttp serves the login application.
- TCP/443: Search Base is served for `mango.ttp`, `order.ttp`, and the short Analytics alias `m.ttp`; all resolve to the same target and use the default SSL vhost.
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

1. The original PHP source is only partially recovered. Ivan's target-host transcript exposes the staging login's MongoDB client, collection, raw `find()` filter, cursor iteration, BSONDocument array access, session assignment, and redirect. The remainder of staging `index.php`, `home.php`, and Search Base source is still unavailable. Do not claim byte-for-byte source identity.
2. MongoDB Server and Shell 4.0.12 are directly observed. The Composer target scan confirms the `alcaeus/mongo-php-adapter` 1.1.9 source commit; exact original `mongodb/mongodb` and `psr/log` versions, PHP patch release, and PHP extension version remain unestablished. Record reconstruction pins without claiming they are original.
3. Analytics is a documented dead end. TTP preserves its pivot-table/pie-chart appearance with local HTML, CSS and Canvas code. No Flexmonster runtime, CodePen key, external CDN, or CodePen hostname is used. The screenshot-backed data remains intentionally partial.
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
| Search Base returns zero results; Analytics is a local pivot-style table and Canvas pie chart | app/searchbase/index.php; app/searchbase/analytics.php; app/searchbase/assets/analytics.js; app/searchbase/data/startup-density.json; app/searchbase/assets/searchbase.css | Docker build checks local JS presence and rejects external Flexmonster/CodePen references; tests/consistency.py and tests/smoke.sh check the local renderer, data and `m.ttp` alias | Runtime pending; Analytics is a local visual reconstruction, not the original Flexmonster runtime |
| Composer metadata publicly identifies MongoDB dependencies | app/staging/composer.json; Composer 2.2.24 build | Docker build verifies package versions and source references; tests/smoke.sh parses vendor/composer/installed.json and checks all three packages | Pending runtime |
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

- The original staging/Search Base PHP source is only partially public. The top of staging `index.php` is recovered from a target-host transcript; the remaining page source is reconstructed from visible behavior and screenshots.
- Analytics is now fully local: `analytics.php`, `assets/analytics.js`, and `searchbase.css` render the pivot-style table and Canvas pie chart without Flexmonster, CodePen licensing, external scripts, or external stylesheets. The short player-facing host is `m.ttp`.
- The Web Flag is a TryToPwn-only service_reference field on the existing admin document, displayed on the authenticated home page. It is explicitly not an original HTB field.
- Composer 2.2.24 generates a newer installed.json wrapper than Composer 1. The public package disclosure is preserved, but the exact legacy metadata shape is a documented reconstruction difference.
- MongoDB 4.0.12 server/shell packages are pinned by SHA256. The original Bionic OpenJDK 11.0.4 package metadata is preserved, but its `.deb` is not retrievable from checked official mirrors; the current build uses Bionic 11.0.19 with a documented jjs size variance. Exact original PHP patch, PHP extension version, Composer package set and private application source remain unestablished.
- The external NoSQLi -> SSH -> su -> jjs -> root SSH player-path E2E is authored in `tests/player-path.py` and wired into the Mango workflow. The harness generates a one-time Ed25519 key pair, copies only the public key into the target, and requires jjs to install it into root's `authorized_keys`; the private key stays on the runner and is used for the external root SSH assertion. The test has not yet passed. G3.5 remains BLOCKED until Docker build, health, normal-business smoke, HTTP/HTTPS page review and the complete player-path test pass.


## G0 status

Reference identity, ports, virtual-host behavior, visible pages, MongoDB 4.0.12 query mechanism, recovered credentials and account pivot are source-verified. The original staging login's query/cursor/session sequence is partially source-recovered. The original Analytics host clue is documented for provenance only; TTP uses local rendering under `m.ttp`. The original jjs metadata and Bionic OpenJDK 11.0.4 package record are source-verified; the current reconstruction uses 11.0.19 with an explicit 32-byte jjs size variance. Adapter 1.1.9 is confirmed; remaining Composer package versions, exact PHP patch/extension versions and private application source remain unavailable.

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
- Static review found the NoSQL smoke test referenced `$regex` through an unset shell variable under `set -u`; the request key now escapes `$` directly. `bash -n` passed after the correction. Build #124 (`51600937661`) is still reported in progress at `Build Mango image`; its last GitHub job update is stale, and no runtime steps have started.
- Web curriculum consistency #3791 (`51600937641`) passed for corrected NoSQL smoke-test commit `ea3ca3f5f8b5f3f8b343fd1ae8515c039e2d63a6`.
- Workflow commit `b526d66f50c3c165ec8296c5e25686136f468f55` queues build #125 (`51611644885`) with Buildx Docker export using gzip level 1, a 45-minute build timeout, a 60-minute job timeout, and runner storage diagnostics. It is queued behind #124; no image or runtime pass is claimed.

## Source recovery update — 2026-12-25

- The public target-host transcript exposes the original staging login sequence: `require 'vendor/autoload.php'`, `new MongoDB\\Client("mongodb://localhost:27017")`, `$client->mango->users`, the raw `find()` filter, cursor iteration, `$obj['username']` session assignment, and redirect to `home.php`. The local login file now follows those observed operations. The exact request guard and remainder of the source remain unrecovered.
- The original Composer metadata contains the adapter source reference `93b81ebef1b3a4d3ceb72f13a35057fe08a5048f`; Git tag `1.1.9` resolves to that commit. The project dependency declaration now includes `alcaeus/mongo-php-adapter: 1.1.9`, alongside existing pins for `mongodb/mongodb: 1.5.1` and `psr/log: 1.1.0`.
- Docker build-time checks now verify the installed package versions and source references, and confirm the adapter's legacy `Mongo/Mongo.php` file is present.
- The login form restores the observed `form-field animation a3/a4` classes and staggered `a1`–`a6` animation timing from the upstream animated login template.
- The 0xdf Analytics screenshot has been transcribed into `app/searchbase/data/startup-density.json`: 1977–1982 values for eight visible groups, plus 1978 values for Oregon-Washington (320) and Washington (284.8). The 1983 column is clipped and those values remain omitted.
- The screenshot's ten labels map to official 2015 Kauffman metro profiles: Phoenix-Mesa-Glendale (Arizona), Denver-Aurora-Broomfield (Colorado), Miami-Fort Lauderdale-Pompano Beach (Florida), Atlanta-Sandy Springs-Marietta (Georgia), St. Louis (Missouri-Illinois), Las Vegas-Paradise (Nevada), New York-Northern New Jersey-Long Island (New York-New Jersey-Pennsylvania), Charlotte-Gastonia-Rock Hill (North Carolina-South Carolina), Portland-Vancouver-Hillsboro (Oregon-Washington), and Seattle-Tacoma-Bellevue (Washington).
- The original 0xPThree writeup records the historical `*.codepen.io` license behavior and `mango.htb.codepen.io` host alias. TTP does not copy that dependency: the player-facing replacement is the short `m.ttp` host, served locally by the HTTPS default vhost.
- The original page's exact Flexmonster patch and report JSON are not needed for the TTP reconstruction. The local page reproduces the visible table/chart interaction without the commercial runtime.

## Analytics source recovery — 2026-12-25

- The 0xdf screenshot shows Flexmonster's native toolbar, classic pivot grid, row fields `STATES` and `CITY`, column field `YEAR`, measure `Average of Startup Density`, and a pie chart filtered to 1978. The visible 1978 labels and values are: Arizona 265.6; Colorado 293.5; Florida 254.5; Georgia 262.7; Missouri-Illinois 327.8; Nevada 268.3; New York-New Jersey-Pennsylvania 219.5; North Carolina-South Carolina 246.3; Oregon-Washington 320; Washington 284.8.
- The exact visible table values for 1977–1982 are recorded for the first eight metro groups. The Oregon-Washington row's numeric cells are hidden by the horizontal scrollbar, and Washington's row is below the visible table viewport. Their exact 1978 values are visible in the pie chart. The 1983 column is clipped at the right edge. All other cells are intentionally omitted.
- The 2015 Kauffman Metro Trends report identifies the corresponding metro/state pairs and describes Startup Density as startup firms per 100,000 resident population, based on Census BDS and BEA population data. This confirms the measure and metro identities; the exact cells above are transcribed from the original Mango screenshot, not calculated from the report charts.
- Do not substitute the 2017 Kauffman Index data as a drop-in: its Startup Density denominator is based on the existing employer-business population, whereas the 2015 screenshot/report metric is per 100,000 resident population.
- The local page now builds the pivot-style HTML table from the screenshot-backed records and draws the selected-year pie chart with Canvas. The year selector updates the chart and legend. All assets are served locally; no Flexmonster or CodePen request is made.
- The original full CSV and original report JSON remain unavailable. The checked-in JSON is a 50-record screenshot-backed slice and must not be described as the full Kauffman data export.
- The short `m.ttp` hostname is served by the HTTPS default vhost and included in the generated certificate SAN alongside `order.ttp` and `mango.ttp`. The Docker build verifies the SAN, and the container healthcheck requests `/analytics.php` through `m.ttp`. The historical CodePen host is not required in the player's hosts file.
- The external player-path test now forces an SSH PTY for the `su - admin` password prompt directly. It no longer nests a `script` PTY inside SSH; the same test continues to verify the User Flag, jjs key write, root SSH login, and direct-admin SSH denial.
- The Docker build removes the temporary `jjsprobe` account after the SGID identity probe; Ubuntu's `userdel` also removes its now-unused private primary group, leaving no test-only account/group in the final image.
- The container healthcheck now validates the live `mango.users` collection after startup: exactly two documents, both original ObjectIds, the original field sets (plus only the TTP `service_reference` on admin), and only MongoDB's automatic `_id_` index.

## Local Analytics implementation — 2026-12-25

- The original Mango page used Flexmonster with a CodePen-scoped key. That is retained as historical source evidence only; TTP must not load `cdn.flexmonster.com`, `codepen.key`, or any `codepen.io` host.
- The TTP implementation uses `analytics.php` + `assets/analytics.js` + local CSS. The table is native HTML; the pie chart is drawn on a Canvas 2D context. The year selector updates the chart and legend from the checked-in screenshot slice.
- The only player-facing Analytics alias is `m.ttp`. It is served by the default HTTPS vhost and included in the generated certificate SAN. Players do not need any CodePen hostname.

## Build performance update — 2026-12-25

- The Mango GitHub Actions build uses Buildx with the GitHub Actions cache backend (`scope=mango`). The Dockerfile is single-stage, so `mode=min` retains the final image's complete layer chain without exporting redundant intermediate-stage records.
- The image is loaded with `--load`; forced gzip recompression and unconditional `--pull` are removed. This targets the previously observed BuildKit image-export bottleneck and allows cached base/application layers to be reused.
- `composer.json` is copied only after the Ubuntu, MongoDB, PHP and OpenJDK system-dependency layer. A Composer-only change therefore invalidates Composer installation and later layers, not the expensive system package installation layer.
- Mango workflow concurrency cancels an older in-progress build when a newer commit for the same branch arrives, preventing stale image builds from occupying the runner.
