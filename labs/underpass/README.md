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

The integrated challenge deliberately does not name SNMP, daloRADIUS, Mosh, exact paths, or credentials. The public HTTP root uses the actual Ubuntu Apache package's default landing page, rather than a custom mock. Service and application identification must be earned by enumeration; SNMP advertises general internal-host information rather than directly naming the Web product. Focused challenges may indicate a technology category as their explicit learning objective, whereas the integrated scenario does not spoil the sequence.

The image includes the original upstream operator and end-user portals, JavaScript, CSS and all original PHP pages. **Availability of original source is not proof that every administrative workflow works:** CI exercises actual operator login and CSRF, nine populated RADIUS accounts and their normal UI display, credential-hash visibility only after login, protected account details, and selected native management/reporting and end-user login screen rendering. The dedicated workflow also exercises database-only insert, update, and delete of a disposable business record, then restores the original nine records. This proves MariaDB write capability, **not** that the native Web form create/edit/delete operations work. Billing/NAS integration, report generation with live accounting data, and full Web CRUD are not considered verified without separate tests. Full RADIUS NAS authentication is deliberately not provided.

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

[CI #46972709425](https://github.com/10010100111000/AttackBoxModule/actions/runs/46972709425) passed native source build, service startup and health, flag-answer synchronization, SNMP, SSH listener, MariaDB, `sudo -l`, and real upstream operator authentication and management user listing from an independent HTTP client. The original historical SQL schema mix had to be aligned to `utf8mb4_general_ci` for correct joins; the PHP app was left unchanged.

The dedicated job checks startup and ordinary service functionality. It **does not** claim that an independent attacker completed SSH password authentication or an interactive encrypted Mosh UDP/PTY session. This distinction remains open for acceptance; neither an E2E exploit chain nor Worker installation is a requirement of this CI. Release/merge readiness must be assessed against the scoped checks and actual service functionality, not claimed from an SSH port-open test alone.
