# HTB UnderPass — source-backed next Lab selection

**Selection:** approved next NEW Lab after the merged Down and Cronos Labs.  
**State:** design selected, implementation **not started**, no Dockerfile/Challenge/CI yet.  
**Work branch:** `lab/htb-underpass` (same branch will carry implementation; no duplicate research-only PR).  
**Main source of truth for implemented Labs:** `catalog/web-curriculum.json` (UnderPass is not added until a genuine target exists).

## 1. Evidence and machine identity

- [Official HTB UnderPass](https://www.hackthebox.com/machines/underpass): Easy, Linux; released **2024-12-21**, retired **2025-05-10**.
- [0xdf full original writeup](https://0xdf.gitlab.io/2025/05/10/htb-underpass.html): confirms authentic TCP 22/80, UDP 161, publicly readable net-snmp metadata, daloRADIUS operator login (reported UI **2.2 beta**), RADIUS-user MD5 hash, SSH `svcMosh` and `(ALL) NOPASSWD: /usr/bin/mosh-server`.
- [Independent community reproduction](https://k41r0s3.github.io/Hack-The-Box/Write-ups/UnderPass/), [technical cross-check](https://niklas-heringer.com/penetration-testing/breaking-htb-underpass/).
- Genuine upstream application: [lirantal/daloradius](https://github.com/lirantal/daloradius), GPL-2.0. **Do not use today's master/2.4 and pretend it is the old 2.2 beta.** The original login page calls itself 2.2 beta; an exact commit/tag with matching routes and schema must be identified and pinned before building the Lab.
- [Official Mosh / mosh-server manual](https://manpages.debian.org/unstable/mosh/mosh-server.1.en.html): actual interactive UDP sessions on configurable ports.

## 2. Why this is next

- **Novel entry point:** pure TCP scan reveals only SSH and an unhelpful Apache page; the learning event is discovering UDP 161/SNMP. Cronos already covers DNS zone transfer; UnderPass uniquely covers SNMP MIB enumeration.
- **Authentic infrastructure:** real `snmpd`, real daloRADIUS PHP UI, MariaDB-backed RADIUS users, FreeRADIUS where original service requires it, OpenSSH, real `mosh-server` and `mosh-client`; no custom mock login, fake command API, or fabricated SUID.
- **One small-Linux-Lab design:** one Docker container with internal service processes. No browser automation, nested Docker, Windows/host exploitation, or multi-machine topology.
- **Variety:** Linux Fundamentals network/service enumeration and SSH credential analysis, with a dedicated Linux Privilege Escalation stage. Not another basic SQLi/RCE Lab.
- **No forced online brute force:** original path uses the documented operator default credential followed by weak MD5 RADIUS data; the analysis stage is *offline* hash recovery. Avoid adding a password-spray gate or expensive dictionary loops to CI.

### Candidate comparison

| Candidate | Distinct value | Implementation risk / reason not chosen now |
|---|---|---|
| **UnderPass (selected)** | SNMP + real daloRADIUS + SSH + Mosh UDP | **Medium**: pin old daloRADIUS and prove interactive UDP client end-to-end |
| Previous | Next.js **15.2.2** middleware bypass (CVE-2025-29927), download traversal, Terraform | **Medium-high**: original custom Terraform provider is not publicly distributed; avoid faking the Root stage |
| Health | Webhook redirect SSRF -> old Gogs SQLi -> SSH -> local service root-file read | **High**: Gogs **0.5.5** from 2014 and Laravel service integration require substantial compatibility work; Cronos already tests root Artisan trust |
| Nineveh | Two Web interfaces, phpLiteAdmin file/code inclusion, SSH key hidden in image, port knocking, chkrootkit | **High**: two weak-password guess gates and old chkrootkit root code; not ideal for no-bruteforce preference |

The comparison is not a permanent exclusion of other machines. All remain in the frozen research inventory.

## 3. Single-target services and authenticity checks

| Service | Port / role | Reproduction constraints |
|---|---|---|
| Apache | **80/tcp** | Default landing page looks uninteresting; the genuine daloRADIUS operator login lives at its real `/daloradius/app/operators/` route, not a fake replacement |
| OpenSSH | **22/tcp** | `svcMosh` account really authenticates using password recovered from real RADIUS records |
| net-snmp | **161/udp** | Actual SNMPv2c `public` query exposes system name/app name as in original; no HTTP stand-in |
| MariaDB | Local socket / internal service | Actual daloRADIUS database tables including `radcheck`; operator dashboard displays native data |
| FreeRADIUS | **1812/1813 UDP**, if verified | Use actual FreeRADIUS for real RADIUS auth/accounting if original functionality requires it; do not confuse the web admin with the RADIUS daemon |
| Mosh | **60000–61000/udp** by default | The sudo rule permits `/usr/bin/mosh-server`; use a **fixed test port** (e.g. 60002/udp) for CI, but allow normal Mosh session behavior in the target. SSH alone cannot substitute for its UDP data session |

**Key compatibility gate:** the online attacker Box / target must have direct, bidirectional UDP inside the same isolated target network. Cronos already demonstrates UDP DNS in a target Lab; this does **not** by itself prove Mosh high-UDP port traversal and PTY interaction. Test the Mosh network path before asserting the Lab is feasible. If unavailable, explicitly report it rather than using fake Mosh messages or an HTTP shell substitute.

Original 0xdf service fingerprints: Ubuntu 22.04, Apache 2.4.52, OpenSSH 8.9p1, Mosh 1.3.2; daloRADIUS operator UI advertises 2.2 beta. Exact distro security patch revisions can differ while preserving app/config issues. Avoid old kernel CVEs and kernel/host privilege access.

## 4. Authentication and privilege path (one machine)

1. Discover UDP SNMP after the default TCP and HTTP pages give minimal leads.
2. Read real `sysName`/`sysContact` from SNMP; discover genuine daloRADIUS. Use private lab domain names (e.g. `underpass.test`) rather than any original `.htb` hostname.
3. Find the actual daloRADIUS **operators** page. Verify normal wrong-credential failure and documented default-credential login through the unmodified upstream application.
4. Enumerate actual RADIUS user records (historical `svcMosh` MD5 value), recover the weak password **offline**, and log in via actual OpenSSH.
5. Examine `sudo -l`; real `sudo /usr/bin/mosh-server new -p <fixed-UDP-port>` prints a Mosh connection key. Establish a real encrypted UDP session from `mosh-client` with an interactive PTY. Only then can root-owned data be read as **container UID 0**.

Do not require a root-access test to escape the Docker container. No Worker deployment work.

## 5. Flag and Challenge design

**Preferred:** up to **four graded checkpoints**, but do not force four if actual upstream operator UI or SNMP MIB has no natural data field that serves as a Flag. The original had User/Root objectives; any extra markers are explicitly TryToPwn assessment data.

| Stage | Proposed output | Integrity boundary |
|---|---|---|
| SNMP Discovery | Optional SNMP Flag in actual agent MIB config; keep original application-discovery clue | Public to anyone knowing SNMP community; do not imply auth protection |
| Operator Access | Optional flag in real visible daloRADIUS operator-managed data (e.g. standard RADIUS reply attribute **only if genuinely displayed in pinned version**) | Accessible to real operator session; no simulated dashboard response |
| SSH User | `/home/svcMosh/user.txt` / actual Unix file permissions | Available through true `svcMosh` SSH account |
| Root | `/root/root.txt` mode `0600` owned by root | Read by real root Mosh session; no sudo-cat shortcut inserted into Challenge |

One `underpass` Lab image; one cumulative integrated Challenge plus focused *Linux Fundamentals* SNMP/service-and-credential Challenges and a *Linux Privilege Escalation* Mosh Challenge. A Web Security Challenge for operator default authentication is optional if it has a genuinely separate objective. Do **not** create a separate image per Challenge.

Generate versioned Flag(s) during CI/release image build, record them in one immutable release Manifest and synchronize `quiz.answer` in each Challenge. No runtime Flag generation or Worker injection.

## 6. Acceptance and implementation order

1. **Source pin first.** Locate the original-era 2.2 beta daloRADIUS source commit and upstream license; verify PHP support, operator login, real schema and display of the RADIUS user hash. If no verifiable upstream source exists, do not author a replacement UI and call it source-accurate.
2. **Small network spike.** On an isolated single container, prove genuine `snmpd` UDP query, SSH, sudo's exact Mosh allowlist, and a real `mosh-client` PTY session to a fixed UDP port. No fake handshake.
3. Assemble authentic daloRADIUS + MariaDB (and FreeRADIUS where needed). Seed genuine user and operator data from fixed versioned release inputs. Fail the image build if operator authentication or actual database schema breaks.
4. Add User / Root Flags using actual UNIX permissions; decide only then whether the optional SNMP/operator Flags are natural. Use *one* image, healthcheck, minimal runtime packages, transparent component list, exact resource measurements (size, memory, startup, PIDs).
5. PR CI: image build, health/real service checks, exact Flag answer synchronization, and an **independent network-only** E2E. Confirm wrong password fails, real SNMP and real operator login work, recovered user credentials login over SSH, unprivileged user cannot read root, and actual Mosh session reaches root. CI attacker image must never be published as a Lab.
6. Keep PR **Draft** until current-head checks pass; update `catalog/web-curriculum.json` only when an actual Lab implementation exists, not now. Record evidence URLs/commit SHA and generated inventory when verified.
7. No changes to the Nuxt backend, Worker deployment, VPN implementation or runtime scheduling. Deployment after merge belongs to the user.

## 7. Caveats

- SNMP and daloRADIUS imply at least one UDP surface; exposing just `80/tcp` will make the original path impossible.
- Real Mosh requires an encrypted UDP terminal session. Directly invoking `sudo cat /root/root.txt` would not reproduce the intended privilege path.
- Latest daloRADIUS releases 2.3/2.4 have changed operator/session handling. Installing `master` is not evidence of the historical 2.2 beta application.
- No official HTB VM image, copyrighted screenshot/logo, or user-held original Flag is redistributed.
