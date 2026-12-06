# Oouch

**Source:** Hack The Box Oouch (Linux / Hard, released 2020-02-29).
**Implementation branch:** `lab/htb-oouch`
**Research plan:** `docs/research/OOUCH_LAB_PLAN.md`
**Primary reference:** https://herolab.usd.de/hack-the-box-oouch-writeup/

## Status

The initial single-container runtime, original D-Bus contract, application services, SSH identities, and versioned flags are being assembled. Docker build and full player-path E2E have not yet passed. Do not treat the current branch as release-ready.

## Complete attack path

1. Anonymous FTP exposes `project.txt`, identifying Flask Consumer and Django Authorization Server.
2. Register a consumer account and an authorization-server account.
3. Exploit the consumer account-link CSRF through the administrator URL visitor to link the local qtc consumer account to the player's OAuth identity.
4. Use OAuth login to become local qtc and read the administrator Documents page.
5. Use the developer credentials in `dev_access.txt` to register a confidential OAuth client with an attacker-controlled redirect URI.
6. Exploit the authorization-server GET approval / missing CSRF validation through the administrator URL visitor.
7. Exchange the captured authorization code and query `/api/get_ssh/` to retrieve the qtc SSH private key.
8. SSH to the public qtc account and use its separate `~/.ssh/id_rsa` key to reach the internal `qtc-app` account on loopback port 2222.
9. Read the consumer source and Flask secret, forge the qtc session and Flask-WTF CSRF token, then send a raw uWSGI POST to `/contact` with a crafted `REMOTE_ADDR`.
10. The real Flask worker runs as www-data and calls the private system D-Bus. The root-owned service interpolates the address into the original iptables command, yielding target-container UID 0.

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
| System D-Bus | Private target-local bus and root-owned Oouch Block service |

The single MariaDB daemon has separate `Consumer` and `Authorization` schemas and separate users. The qtc-app account models the original consumer-container qtc user as a distinct Unix identity, but not as a second Docker network namespace.

## Isolation boundary

- Real `dbus-daemon`, real system-bus policy, and real root-owned C service.
- Original D-Bus name `htb.oouch.Block`, object path `/htb/oouch/Block`, interface `htb.oouch.Block`, method `Block(string)`.
- Only www-data can call the privileged service; qtc-app is denied.
- No Worker host D-Bus socket, Docker socket, host filesystem mount, `--privileged`, or `NET_ADMIN`.
- Root is target-container UID 0 only. The iptables command may fail because the container has no NET_ADMIN; shell injection remains real and is tested with a root-owned marker inside the disposable target.

## Flags

| Stage | Location | Release |
|---|---|---|
| Web | Administrator Documents → security_review.txt | 0.1.0 |
| User | /home/qtc/user.txt | 0.1.0 |
| Root | /root/root.txt | 0.1.0 |

Flag manifest: `flags/releases/0.1.0.json`. Generate a new version with `python scripts/generate_oouch_release.py --version 0.2.0`.

## Credentials seeded for the Lab

The developer credentials are deliberately disclosed in the administrator's `dev_access.txt` document. Administrator bot credentials are internal service configuration and are not intended as player credentials. SSH keys are generated at container startup; the qtc private key is stored in the authorization profile and returned only through the vulnerable OAuth resource API.

## Build

```sh
docker build -t ttp-oouch -f labs/oouch/Dockerfile labs/oouch
docker run --rm -p 21:21 -p 22:22 -p 5000:5000 -p 8000:8000 -p 21100:21100 ttp-oouch
```

For local testing, map `consumer.oouch.htb` and `authorization.oouch.htb` to the target address in the attacker's hosts file.
