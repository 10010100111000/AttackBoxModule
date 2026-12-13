# Oouch

**Source:** Hack The Box Oouch (Linux / Hard, released 2020-02-29).  
**Implementation branch:** `lab/htb-oouch`  
**Research plan:** `docs/research/OOUCH_LAB_PLAN.md`  
**Primary reference:** https://herolab.usd.de/hack-the-box-oouch-writeup/

## Status

**Status: Full player-path CI passed; PR #249 merged to main on 2026-12-07**

The complete three-stage player path, normal Consumer and Authorization workflows, Flag boundaries, source-visibility checks, and generated Challenge writeups passed the dedicated workflow:

- [Oouch Lab acceptance — Run #85](https://github.com/10010100111000/AttackBoxModule/actions/runs/47752519387)

The workflow verifies the Web Flag through the administrator Documents page, the User Flag through the recovered SSH key, and the Root Flag through the uWSGI/D-Bus path. It does not read either Flag directly with `docker exec cat` to simulate a player. The latest run also verifies both applications' normal workflows and their static assets. PR [#249](https://github.com/10010100111000/AttackBoxModule/pull/249) was merged into `main` on 2026-12-07 (merge commit `eab2695d58f1520b3e28f1e6eb8ee40b9fa81700`).

Measured footprint: 589,116,145 bytes uncompressed, 149,955,442 bytes gzip-compressed, 6.8 seconds to healthy, 270.5 MiB steady-state memory, 54 container PIDs (26 processes in `ps -ef`).

## Merged PR validation status

PR [#249](https://github.com/10010100111000/AttackBoxModule/pull/249) is merged. The final PR-head acceptance [Run #111](https://github.com/10010100111000/AttackBoxModule/actions/runs/47756416056) passed the full three-stage player path, normal Consumer and Authorization workflows, filesystem visibility checks, and all Flag boundaries.

Additional PR checks passed:
- [Web curriculum consistency #1939](https://github.com/10010100111000/AttackBoxModule/actions/runs/47756415531)
- [Lab Writeup consistency #325](https://github.com/10010100111000/AttackBoxModule/actions/runs/47756415597)
- [Target image build #1936](https://github.com/10010100111000/AttackBoxModule/actions/runs/47756415738)

The first PR-head attempt caught a missing granular learning-focus field and a stale generated coverage report. Both were corrected; the latest curriculum and generated-report checks pass. The PR is merged and the machine-research queue should reflect that state. No GHCR publication or Worker deployment has been performed.

## Independent desktop frontend review

The audit branch adds `.github/workflows/oouch-frontend-review.yml`, which builds the same real target and runs a separate Chromium client at a 1440×1000 desktop viewport. It reviews the Consumer and Authorization home, registration, login/logout, profile, OAuth landing and Contact pages; verifies ordinary-member navigation and administrator/developer route boundaries; and checks the local stylesheets and horizontal layout.

The review uses only synthetic accounts and contact text. It does not load, read or screenshot the administrator Documents page because that page contains the Web checkpoint Flag. It does not execute vulnerability payloads or perform mobile viewport testing. The final run [#47793991239](https://github.com/10010100111000/AttackBoxModule/actions/runs/47793991239) passed all 128 checks. Consumer and Authorization home, registration, profile, OAuth, Contact and role-boundary screenshots were inspected at desktop size; the administrator Documents page was not loaded or captured.

## Complete attack path

1. Anonymous FTP exposes `project.txt`, identifying Flask Consumer and Django Authorization Server.
2. Register a Consumer account and an Authorization account.
3. Exploit the Consumer account-link CSRF: submit the valid OAuth callback to the administrator URL visitor, which visits it with qtc's authenticated Consumer session.
4. Use OAuth login to become the local qtc Consumer account and read the administrator-only Documents page.
5. Use the developer credentials disclosed in Documents to register a confidential OAuth client with an attacker-controlled redirect URI.
6. Exploit the Authorization server's GET approval / missing CSRF validation through the administrator URL visitor.
7. Exchange the captured authorization code and call `/api/get_ssh/` to retrieve qtc's SSH private key.
8. SSH to the public qtc account and read the User Flag.
9. Use qtc's separate `~/.ssh/id_rsa` to SSH to the internal qtc-app account on loopback port 2222.
10. Read the Consumer source and Flask secret, forge the qtc session and Flask-WTF CSRF token, then send a raw uWSGI POST to `/contact` with a crafted `REMOTE_ADDR`.
11. The real Flask worker runs as www-data and calls the private system D-Bus. The root-owned C service interpolates the supplied address into the original iptables command, yielding target-container UID 0.

The alternate uWSGI `UWSGI_FILE=exec://` behavior is documented as an unintended shortcut, not the primary path.

## Runtime topology

The original machine uses two application containers, two database containers, and a host-level D-Bus service. The current Worker contract is a single Linux Docker target, so the reconstruction consolidates services inside one target image:

| Listener | Service |
|---|---|
| TCP/21 | Anonymous read-only FTP |
| TCP/22 | Public SSH as qtc |
| TCP/5000 | Nginx → Flask Consumer |
| TCP/8000 | Nginx → Django OAuth Authorization Server |
| 127.0.0.1:2222 | Internal-only SSH as qtc-app |
| /tmp/uwsgi.socket | Flask uWSGI socket, mode 0666 |
| /run/oouch/authorization.sock | Authorization uWSGI socket |
| System D-Bus | Private target-local bus and root-owned Oouch Block service |

The single MariaDB daemon has separate `Consumer` and `Authorization` schemas and separate database users. qtc-app models the original Consumer-container qtc user as a distinct Unix identity, but not as a second Docker network namespace.

### Normal application functionality

| Application | Normal functionality |
|---|---|
| Consumer | Home, About, register, login, logout, profile, OAuth account connection, OAuth login, contact messages and administrator-only Documents |
| Authorization | Home, register, login, profile read/update, OAuth client registration, administrator-only application list, authorization/token endpoints and user/SSH resource APIs |

The Contact form stores ordinary messages and the administrator URL visitor processes submitted links. CI covers registration, login, profile, OAuth, contact, access control and logout flows. The Authorization application list remains protected by the administrator-only Basic Authentication gate.

## Challenge goals and writeups

| Challenge | Primary focus | Required Flag |
|---|---|---|
| Oouch Web | Consumer OAuth account-link CSRF | Web |
| Oouch User | Authorization CSRF, SSH key disclosure and qtc SSH | User |
| Oouch Root | qtc-app pivot, uWSGI session forgery and D-Bus command injection | Root |

Each Challenge is a standalone entry point from the public target and requires only its own Flag submission. The underlying Oouch attack path is naturally sequential: reaching the User or Root objective still involves the earlier vulnerabilities, but players do not need to complete or submit another Challenge first.

The generated User and Root Writeups retain all prerequisite attack-chain sections so either document is complete when followed from a fresh target. The master writeup is `labs/oouch/writeup.md`. Challenge writeups are generated from the master with `scripts/sync_challenge_writeups.py`; the CI `--check` step verifies that the generated files remain synchronized.

## Isolation boundary

- Real `dbus-daemon`, real system-bus policy, and real root-owned C service.
- Original D-Bus name `htb.oouch.Block`, object path `/htb/oouch/Block`, interface `htb.oouch.Block`, method `Block(string)`.
- Only www-data can call the privileged service; qtc-app is denied.
- No Worker host D-Bus socket, Docker socket, host filesystem mount, `--privileged`, host networking or `NET_ADMIN`.
- Root is target-container UID 0 only. The iptables operation may fail because the target lacks NET_ADMIN; the shell-injection boundary is verified with a root-owned marker and a Flag copy confined to the disposable target.
- The CI acceptance harness and this README are not copied into the target image. The test harness is copied into a disposable CI container only after the player-visible filesystem permissions have been checked.

## Source, reuse and licenses

The original Oouch application source was not found in the public sources reviewed. The application code and small HTML/CSS templates are original Lab-specific reconstructions based on the documented behavior. No complete third-party application, website theme, template bundle or external asset pack was reused.

The direct component versions, source references and major license identifiers are recorded in `source-lock.json` and `THIRD_PARTY_NOTICES.md`. Django 2.2.28 and Django OAuth Toolkit 1.2.0 are compatibility reconstruction pins, not claims about the original server. Transitive Python and Debian packages retain their upstream notices in package metadata and `/usr/share/doc`.

## Flags

| Stage | Location | Release |
|---|---|---|
| Web | Administrator Documents → security_review.txt | 0.1.0 |
| User | `/home/qtc/user.txt` | 0.1.0 |
| Root | `/root/root.txt` | 0.1.0 |

Manifest: `flags/releases/0.1.0.json`. The release generator reuses an existing version's immutable Flag values; a new version is required to rotate them.

## Build and run

~~~sh
docker build -t ttp-oouch -f labs/oouch/Dockerfile labs/oouch
docker run --rm \
  --security-opt=no-new-privileges \
  --cap-drop=NET_ADMIN --cap-drop=SYS_ADMIN \
  -p 21:21 -p 22:22 -p 5000:5000 -p 8000:8000 -p 21100:21100 \
  ttp-oouch
~~~

For local testing, map `consumer.oouch.test` and `auth.oouch.test` to the target address in the attacker's hosts file. Player-facing Challenge briefs intentionally start from the target IP and do not disclose these names; the OAuth redirect reveals them during enumeration.

## Credentials seeded for the Lab

Developer credentials are deliberately disclosed in the administrator's `dev_access.txt` document. Administrator bot credentials are internal service configuration and are not intended as player credentials. SSH keys are generated at container startup; qtc's private key is stored in the Authorization profile and returned only through the vulnerable OAuth resource API.

## Project lab hostnames and normal identity flow

The reconstructed Consumer uses `consumer.oouch.test:5000` and Authorization uses `auth.oouch.test:8000`. Nginx, in-container host resolution, application defaults/environment, the seeded OAuth client callback URIs, browser-service allowlists, normal clients and CI aliases use those names together. Internal D-Bus service identifiers are unchanged because they are not DNS names or Web links.

The normal desktop review additionally connects its own two synthetic member accounts through the real consent screen, checks the Consumer callback URI, and signs in through the linked identity after Consumer logout. No administrator session, forged token or authentication bypass is used in that normal flow. The workflow runs on scoped PRs and main changes.
