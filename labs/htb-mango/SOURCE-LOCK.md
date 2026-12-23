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
- OpenJDK 11.0.4 package evidence: https://lists.ubuntu.com/archives/foundations-bugs/2019-December/403992.html
- MongoDB PHP extension release history: https://pecl.php.net/package/mongodb

## Confirmed original behavior

| Area | Original evidence | Reconstruction requirement |
|---|---|---|
| OS | Ubuntu 18.04.2 LTS; kernel 4.15.0-64-generic appears in SSH transcripts | Use Ubuntu 18.04 root filesystem; do not replace with Debian or Alpine |
| SSH | OpenSSH 7.6p1 Ubuntu 4ubuntu0.3 on TCP/22 | Preserve password SSH for mango, deny SSH login to admin, allow root public-key login |
| HTTP | Apache 2.4.29 on TCP/80; default IP/host returns 403 | Keep default HTTP virtual host forbidden |
| HTTP virtual host | staging-order.mango.htb on TCP/80 serves the PHP login page | Use staging-order.mango.ttp; preserve Host-based route |
| HTTPS | Apache 2.4.29 on TCP/443; default site title is Mango | Search Base is served over HTTPS; staging-order host over HTTPS also returns Search Base |
| TLS certificate | CN staging-order.mango.htb; organization Mango Prv Ltd.; email admin@mango.htb | Generate local certificate using corresponding .ttp names; certificate remains a discovery clue |
| Search Base | Sparse Google-like page; search returns zero results; most links are dead; Analytics is the only useful link | Preserve page and zero-result behavior; do not invent a search backend |
| Analytics | /analytics.php presents a Flexmonster-style pivot table and pie chart; its remote Connect/Open options are a dead end | Preserve this rabbit hole without adding an unrelated backend or attack path |
| Login application | PHP index.php accepts username/password; successful authentication redirects 302 to /home.php | Keep the form, POST flow, redirect and under-construction page |
| Composer disclosure | /vendor/composer/installed.json is publicly reachable and reveals MongoDB dependencies | Keep public Composer metadata path and a real MongoDB PHP library |
| Database | MongoDB is the backend; login queries the users collection | Run real MongoDB bound to loopback and seed mango.users |
| NoSQL injection | Request arrays are used directly in MongoDB query filters; $ne bypass and $regex extraction are documented | Preserve nested operator values as BSON documents; do not coerce to strings or strip operators |
| Credentials | admin password is t9KcS3>!0B#2; mango password is h3mXK8RhU~f{]f5H | Use these exact publicly verified credentials, not arbitrary replacements |
| SSH pivot | mango can SSH; admin cannot SSH because AllowUsers is mango root; mango can su to admin | Preserve AllowUsers mango root and local su boundary |
| Mango home | A fresh home has standard shell files and .bash_history -> /dev/null; .dbshell and .mongorc.js can appear after the player uses the Mongo shell | Do not pre-seed interaction-generated files such as .dbshell or .mongorc.js |
| Admin home | admin UID 4000000000, GID 1001, shell /bin/sh; .bash_history -> /dev/null. Interactive jjs use can generate .jjs.history owned root:admin | Preserve UID/GID, /bin/sh, bash-history symlink and default skeleton; allow jjs to create its own history at runtime |
| User flag | Original user.txt is in /home/admin and mode 0400 in independent shell listing | Put TTP User Flag at /home/admin/user.txt, owner admin, mode 0400 |
| jjs | /usr/lib/jvm/java-11-openjdk-amd64/bin/jjs is 10352 bytes, root:admin, mode 6754; mtime 2019-07-18 | Use genuine OpenJDK 11 jjs; assert binary size, owner, group and mode |
| OpenJDK | Ubuntu Bionic package 11.0.4+11-1ubuntu2~18.04.3 was available in July 2019 and provides jjs | Pin this package revision, not the earlier 11.0.2 package |
| Root path | admin uses jjs to read root files or write root's authorized_keys | Preserve real SUID jjs behavior and root-owned SSH directory; no simulated privilege endpoint |

## Component versions and confidence

| Component | Reconstruction pin | Confidence |
|---|---|---|
| Ubuntu | 18.04 Bionic | Confirmed release family; exact rootfs package snapshot unavailable |
| Apache | Ubuntu 2.4.29 package family | Confirmed banner; exact package revision not established |
| OpenSSH | Ubuntu 7.6p1 package family | Confirmed banner; exact package revision 4ubuntu0.3 appears in Nmap |
| OpenJDK | Original evidence points to 11.0.4+11-1ubuntu2~18.04.3; that exact binary package is no longer in the current Bionic package index. The reconstruction installs the currently available Bionic OpenJDK 11 JRE and records its exact dpkg version at build time. | Original 11.0.4 is strongly corroborated by the jjs file timestamp and Ubuntu security notice; reconstructed package is an explicit availability variance |
| PHP | PHP 7.2 on Bionic | PHP patch version not established by inspected public evidence; record actual installed package version |
| MongoDB server | Ubuntu Bionic MongoDB 3.6.3 package family | Backend and package family confirmed by Ubuntu package references; exact original dpkg revision not captured |
| PHP MongoDB extension | PECL mongodb 1.6.0 reconstruction pin | Compatible period release; exact original extension version not confirmed |
| Composer library | mongodb/mongodb 1.5.5 reconstruction pin | Compatible period release; exact original installed.json package version not confirmed |

Do not describe reconstructed package revisions as original host facts when the original package inventory is unavailable. The original jjs package revision is inferred as 11.0.4 from the July 2019 binary timestamp and Ubuntu security notice, but that exact binary package is no longer present in the current Bionic package index. The reconstruction therefore uses the currently available Bionic OpenJDK 11 JRE package and records its exact dpkg version; actual jjs ownership, mode and runtime behavior remain mandatory acceptance checks.

## Service and Host behavior

- TCP/22: OpenSSH.
- TCP/80: default host returns 403; staging-order.mango.ttp serves the login application.
- TCP/443: Search Base is served for both the default host and staging-order.mango.ttp.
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

1. The original PHP source for the staging application and Search Base is not publicly available in the inspected sources. Rebuild observed behavior and page structure; do not claim byte-for-byte source identity.
2. Exact original PHP patch release, MongoDB server package revision, PHP extension version and Composer library version are not established by public writeups. Record reconstructed versions and keep the distinction visible.
3. Analytics is a documented dead end. Preserve the visible pivot-table/chart route, but do not add a server-side analytics backend.
4. Do not use a fake MongoDB service, hard-coded login bypass, or test-only credential endpoint. Authentication must query the real local MongoDB collection.
5. Do not replace jjs with a script or fake SUID executable. The Root path must use the actual OpenJDK 11 jjs binary with the original ownership and permission boundary.
6. Do not add .dbshell or other visible files to mango's home; the original writeup describes it as empty.
7. Do not pre-create .jjs.history: it is a runtime artifact produced by interactive jjs and should be owned by root:admin as a result of the real SUID process.

## G0 status

Reference identity, ports, virtual-host behavior, visible pages, MongoDB query mechanism, recovered credentials, account pivot and jjs privilege boundary are source-verified. Exact original PHP/MongoDB package revisions and original private application source remain unavailable; these are documented reconstruction variances, not invented facts.

## Sources

- HTB official machine page: https://www.hackthebox.com/machines/mango
- 0xdf, HTB Mango: https://0xdf.gitlab.io/2020/04/18/htb-mango.html
- The Gingerbread House, Mango: https://gingerbread.space/writeups/htb/mango/
- OPSEC Bible, Mango: https://opsecbible.hackliberty.org/hacking/Medium/50.html
- Ubuntu OpenJDK 11 package record: https://lists.ubuntu.com/archives/foundations-bugs/2019-December/403992.html
- Ubuntu MongoDB 3.6.3 package record: https://ubuntu.com/security/notices/USN-5101-1
