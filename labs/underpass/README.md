# Underpass

Single Linux target reproducing the original Underpass service composition with **real upstream daloRADIUS 2.2 beta**, not a custom portal. Historical upstream source is pinned to `lirantal/daloradius@2777cb880aa738d0efcc6d4c0b1d6483cdcede6a` (3 July 2024); the original `app/` PHP, Bootstrap, JavaScript and image resources are copied into the image unmodified.

## Included services

- Apache/PHP: native daloRADIUS operator login and management at `/daloradius/app/operators/`
- MariaDB: pinned upstream FreeRADIUS/daloRADIUS schemas with nine real `radcheck` and `userinfo` records (one exercise service account and eight ordinary subscriber records); the extra users are database-only, not Linux SSH accounts
- Net-SNMP: UDP 161 with the system-information clue
- OpenSSH: TCP 22 with the training account `svcMosh`
- Mosh: original `/usr/bin/mosh-server` with restricted passwordless sudo entry; its terminal traffic uses high UDP ports
- Two independent build-baked flags: `/home/svcMosh/user.txt` and `/root/root.txt`

This target does not start a FreeRADIUS **NAS authentication daemon**; the daloRADIUS *management application and its real SQL data* are present. The Web surface is not an imitation of another product.

## Discoverability and feature coverage

The integrated challenge deliberately does not name SNMP, daloRADIUS, Mosh, application entry paths, or credentials. Each Flag objective does explicitly identify the target file (`user.txt` in the obtained user's home directory or `/root/root.txt`) so the learner knows what to submit. The public HTTP root uses the actual Ubuntu Apache package's default landing page, rather than a custom mock. Service and application identification must be earned by enumeration; SNMP advertises general internal-host information rather than directly naming the Web product. Focused challenges may indicate a technology category as their explicit learning objective, whereas the integrated scenario does not spoil the sequence.

The image includes the original upstream operator and end-user portals, JavaScript, CSS and all original PHP pages. **Availability of original source is not proof that every administrative workflow works:** CI exercises actual operator login and CSRF, nine populated RADIUS accounts and their normal UI display, credential-hash visibility only after login, protected account details, and selected native management/reporting and end-user login screen rendering. The dedicated workflow exercises the native daloRADIUS create, edit and delete forms over HTTP with a disposable subscriber, then verifies that the seeded nine records remain. This proves the operator's normal subscriber CRUD path against the actual upstream application and MariaDB. Billing/NAS integration, report generation with live accounting data, operator management and authenticated subscriber-portal workflows are not considered verified without separate tests. Full RADIUS NAS authentication is deliberately not provided.

## Historical PHP compatibility

The original 2024 application includes an older vendored dompdf inside the subscriber notification module. The default legacy fallback declares `__autoload()`, which PHP 8.1 no longer permits. The Docker build removes **only that obsolete fallback declaration**; dompdf's already-existing `spl_autoload_register(DOMPDF_autoload)` path remains unchanged. This is a reproducible compatibility adjustment to a vendored dependency, not a custom replacement for daloRADIUS.

The original HTMLPurifier serializer cache directory is made writable to the PHP process. PDF rendering and subscriber notifications remain unverified as end-to-end features; PHP syntax lint is narrower than an actual PDF-generation test.

## Upstream application feature inventory

The pinned historical daloRADIUS source includes the following genuine application routes. They are not standalone hand-written simulations.

| Area | Upstream entry | Current evidence |
| --- | --- | --- |
| Operator authentication | `app/operators/login.php` | Login and rejection smoke passed |
| User search/list | `app/operators/mng-list-all.php` | Multiple real records and hash visibility verified |
| Account detail | `app/operators/mng-edit.php` | Authenticated detail rendering verified; saving edits unverified |
| User creation | `app/operators/mng-new.php` | Native HTTP form creates a disposable subscriber; record appears in the actual RADIUS listing |
| User editing | `app/operators/mng-edit.php` | Native HTTP form updates a disposable subscriber's real user-info fields |
| User deletion | `app/operators/mng-del.php` | Native HTTP form removes the disposable subscriber; test verifies it is absent afterward |
| Reporting | `app/operators/rep-main.php` | Landing page rendering verified; actual reports unverified |
| Accounting | `app/operators/acct-main.php` | Source included; running page not verified |
| Billing | `app/operators/bill-main.php` | Source included; transactions unverified |
| NAS administration | `app/operators/mng-rad-nas-list.php` | Source included; NAS connectivity unverified |
| Operator management | `app/operators/config-operators-list.php` | Source included; access and mutations unverified |
| Subscriber portal | `app/users/login.php` | Login form rendering verified; authenticated customer workflows unverified |

A full FreeRADIUS daemon, active NAS devices, billing gateways, and customer sessions are not installed. This is a real historical management application with enough native behavior for the intended account-discovery challenge, **not** a production-wide RADIUS installation. Do not advertise unverified screens as fully functional.

## Flag and Challenge policy

`flags/releases/0.1.0.json` is the immutable release manifest. From repository root run `python3 scripts/generate_underpass_release.py --version 0.1.0` to synchronize two Flag seed files and all three Challenge documents. Do not generate or inject new Flags on startup. The same two Flags are reused across an integrated Challenge and focused network-service/Linux privilege-escalation Challenges.

## Build and isolation

```sh
docker build -t underpass:local labs/underpass
docker network create underpass-local
docker run -d --name underpass --network underpass-local underpass:local
docker inspect --format '{{.State.Health.Status}}' underpass
```

Run the AttackBox on the same private training network. TCP 22/80 and UDP 161 must be reachable, and bidirectional high-UDP connectivity is required for an interactive Mosh client. Do not publish the services directly to the public Internet.

## Verified versus outstanding

[CI #46980510404](https://github.com/10010100111000/AttackBoxModule/actions/runs/46980510404) passed native source build, service startup and health, Flag/Challenge synchronization, real SNMP, MariaDB (including temporary read/write/delete checks), SSH listener and banner, sudo allowlist, historical Operator and user PHP syntax lint, and native operator login, account detail and listing from an independent HTTP client. The original historical SQL schema mix had to be aligned to `utf8mb4_general_ci` for correct joins; the PHP app was left unchanged.

A separate [successful staged network Flag verification CI #46987818474](https://github.com/10010100111000/AttackBoxModule/actions/runs/46987818474) independently authenticated over SSH and read the exact User Flag, then used real sudo Mosh UDP/PTY access to execute as UID 0 and read the exact Root Flag. Both reads matched the immutable manifest / Challenge answers. This tests each objective starting at its documented foothold, **not** the complete SNMP-to-credential-recovery chain. Native Web form write operations and ancillary accounting/billing features remain unverified; Worker deployment is out of scope.

## Independent staged Flag read acceptance

The `Underpass target checks` workflow now adds **two network-only stage tests** after the native daloRADIUS / SNMP / database smoke checks. They are not a repeated 0-to-root replay:

| Stage | Test begins at | Actual external read | Acceptance |
| --- | --- | --- | --- |
| User | Known `svcMosh` SSH password after the account-enumeration exercise | An independent unprivileged client authenticates to the real OpenSSH daemon and reads `/home/svcMosh/user.txt` | Retrieved file contents exactly match the `user` release manifest and both User Challenge answers |
| Root | Existing `svcMosh` foothold | The client launches the genuinely allowed `sudo /usr/bin/mosh-server`, connects with real `mosh-client` through UDP 60002, runs `id -u` and reads `/root/root.txt` from that terminal | UID is 0 and retrieved Root Flag exactly matches the release manifest and both Root Challenge answers |

Each stage is a separate invocation on a disposable **UID 65534** test container connected to the same isolated target network. The expected answers are mounted read-only into the test client; the target is never modified or injected with new Flags. The client image is not published. A stage is `passed` only if its own actual file read matches; an open port or a local `docker exec` file inspection does not count.

This validates Flag reachability starting from the relevant already-established access, **not** the independent discovery/recovery of that access from stage zero. It does not imply that every daloRADIUS auxiliary management feature or billing function has been tested.

## Main-branch status and remaining validation

- [PR #135](https://github.com/10010100111000/AttackBoxModule/pull/135) added the authentic daloRADIUS target and was merged on 2026-12-02.
- [PR #146](https://github.com/10010100111000/AttackBoxModule/pull/146) added the independent staged User/Root Flag reads and was merged on 2026-12-02.
- Main-branch image build and GHCR publication succeeded in [run 46988857028](https://github.com/10010100111000/AttackBoxModule/actions/runs/46988857028); the image is published as `underpass-latest`.
- The three Challenge files are `challenges/integrated/underpass/Underpass.md`, `challenges/network-services/underpass/snmp.md`, and `challenges/linux-privilege-escalation/underpass/mosh.md`. They reference the same Lab and reuse the two immutable Flag answers. Public instructions do not reveal the upstream operator URL, password, hash, or Mosh route.
- **Distinguish stage-based Flag reachability from full-chain E2E:** the independent client genuinely reads both Flag files over SSH and Mosh UDP, but initial SNMP enumeration and offline hash recovery are not replayed in these stage tests. This is not evidence of a complete SNMP-to-root replay.
- **Verified native Web CRUD:** `check_operator.py` submits the original daloRADIUS create, edit and delete forms with CSRF tokens, verifies the disposable subscriber and edited user-info values in the real UI, and confirms deletion. These are HTTP form submissions against the pinned upstream application and MariaDB, not direct SQL mutations.
- **Still unverified:** live accounting reports, billing transactions, NAS connectivity/management, operator administration and authenticated subscriber-portal workflows. The source pages exist, but their presence is not evidence that these end-to-end functions are operational. The target intentionally still has no FreeRADIUS NAS authentication daemon.
- Worker deployment is outside this Lab's scope.
