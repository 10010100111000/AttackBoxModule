# CrossFit — IronPulse Performance Club

**Status: implementation in progress.** This is a TryToPwn reconstruction built around publicly documented behavior. It is not an official VM or image.

## Player-facing entry

The only initial hostname given to players is:

- http://gym.trytopwn.test/

Map that hostname to the target IP in the player's hosts file. The remaining virtual hosts are intended to be discovered from the application's behavior and service configuration. No player page, redirect, certificate or Challenge uses an original machine hostname.

## Services

| Service | Port | Notes |
|---|---:|---|
| HTTP | TCP/80 | Public IronPulse site; internal virtual hosts are local-only |
| Explicit FTPS | TCP/21 | Requires AUTH TLS and protected data connections |
| FTPS passive data | TCP/60000-60010 | Limited passive range |
| OpenSSH | TCP/22 | Hank and root key authentication |

The FTP certificate is self-signed for ftp.trytopwn.test. Use an FTPS client that supports explicit TLS and trust the certificate for the isolated lab, or disable certificate verification only for this target.

## Developer provenance and runtime boundary

The repository-only [source lock](SOURCE-LOCK.md) records behavior references, exact reused package versions, licenses and reconstruction boundaries. It is not copied into the target image or player-facing Challenge material. The runtime also restricts SQL seed data, bootstrap and health-check scripts, reviewer source and flag seed files; the E2E checks these permissions from both `www-data` and `hank`.

## Local build

~~~sh
docker build -t ttp-crossfit:local -f labs/crossfit/Dockerfile labs/crossfit
docker run -d --name ttp-crossfit --memory 768m --cpus 2 --pids-limit 256 \
  -p 80:80 -p 21:21 -p 22:22 -p 60000-60010:60000-60010 ttp-crossfit:local
docker inspect -f '{{.State.Health.Status}}' ttp-crossfit
~~~

Add gym.trytopwn.test to the player's hosts file, pointing to the target IP. Internal hostnames resolve to loopback inside the target so the real Chromium review process can reach the local-only virtual hosts.

## Planned Challenge progression

- **Web:** public membership and comment workflows, target-local browser review, cross-origin account management, explicit FTPS and a locally restricted development site. The Web Flag is a TryToPwn teaching extension, stored as a normal protected file and not returned by a dedicated Flag endpoint.
- **User:** continue from the Web service account, inspect the host's provisioning data, recover the ordinary account password offline and retrieve the User Flag over OpenSSH.
- **Root:** inspect the scheduled newsletter workflow, the real upstream mikehaertl/php-shellcommand 1.6.0 dependency and the privileged message archiver. The archive utility is independently reconstructed from public reverse-engineering evidence; it performs real database, filesystem and ZIP operations.

The Lab is one Linux Docker target. Apache/PHP, MariaDB, vsftpd, OpenSSH, cron, Chromium review and the local archive utility share the same target network namespace. There is no privileged container, Docker socket, host mount, host namespace sharing or container escape.

## Acceptance

The Lab is not complete until the target image builds, health checks pass, ordinary business workflows are tested, all three independent Flag stages are obtained by a separate non-root attacker over player-accessible interfaces, the versioned Manifest matches the target seed files and all Challenge answers, generated Challenge writeups match the Lab master, and internal source/seed artifacts are unreadable by the player service and ordinary user. No Worker deployment or GHCR publication is claimed by this README.
