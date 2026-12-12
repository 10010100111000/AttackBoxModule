# Underpass

Single-container Linux Lab based on the original HTB UnderPass service composition.

## Runtime components

- Base OS: Ubuntu 22.04.
- Web server: Apache HTTP Server with PHP.
- RADIUS management UI: upstream daloRADIUS **2.2 beta**, pinned to commit `2777cb880aa738d0efcc6d4c0b1d6483cdcede6a`.
- Database: MariaDB with the upstream FreeRADIUS and daloRADIUS schemas.
- Network management: Net-SNMP with a read-only SNMPv2c community. Its system-name field contains the daloRADIUS service clue; the HTTP directory and Operator page still need to be discovered.
- Remote access: OpenSSH.
- Privileged terminal: Mosh server/client with a restricted sudo rule.

The image contains the actual upstream daloRADIUS application and its native operator/user pages. It does not start a FreeRADIUS NAS authentication daemon; do not describe this image as a complete production RADIUS deployment.

## Exposed ports

| Protocol | Port | Service |
|---|---:|---|
| TCP | 22 | OpenSSH |
| TCP | 80 | Apache / daloRADIUS |
| UDP | 161 | SNMP |
| UDP | 60000–61000 | Mosh terminal traffic |

Mosh requires bidirectional UDP connectivity between the AttackBox and target. Keep the target and AttackBox on the same isolated training network.

## Build and run

~~~sh
$ docker build -t underpass:local labs/underpass
$ docker network create underpass-local
$ docker run -d --name underpass --network underpass-local --network-alias underpass underpass:local
$ docker inspect --format '{{.State.Health.Status}}' underpass
~~~

The health check verifies the native daloRADIUS Operator login page, SSH listener, MariaDB readiness and SNMP system-name response.

## Flags and initialization

The immutable release manifest is `flags/releases/0.1.0.json`. The image bakes its two Flag files at build time:

- `/home/svcMosh/user.txt` — owned by `svcMosh`, mode `0400`.
- `/root/root.txt` — owned by `root`, mode `0600`.

MariaDB is initialized on first start from the pinned upstream SQL schemas and the Lab's RADIUS account records. Container startup does not generate or rotate Flags.

To verify or synchronize a release from the repository root:

~~~sh
$ python3 scripts/generate_underpass_release.py --version 0.1.0
~~~

The generator reuses an existing manifest and updates only `kind: flag` Quiz answers. It must not replace Guided Mode Question answers.

## Known scope and limitations

- The daloRADIUS operator login, account listing and native subscriber create/edit/delete forms are covered by the dedicated HTTP acceptance test.
- Reporting pages are checked for rendering; live accounting data, billing transactions, NAS connectivity, operator administration and authenticated subscriber-portal workflows are not claimed as fully verified.
- The image intentionally contains no FreeRADIUS NAS authentication daemon.
- The target is a training reconstruction. Its daloRADIUS application source is pinned upstream; the host configuration, service records, Flag files and fixed Mosh test port are TTP-specific.
- The Mosh service uses a fixed UDP port during the player acceptance workflow to make the container-network test deterministic.

See `reports/underpass/review.md` for the source comparison, Challenge review, full-chain acceptance evidence and remaining reconstruction boundaries.
