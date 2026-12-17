# CrossFit — IronPulse Performance Club

**Status:** independent implementation and player E2E are complete on the audit branch; this review does not create a PR or merge into main. This is a TryToPwn reconstruction built around publicly documented behavior. It is not an official VM or image.

## Player-facing entry

Open the public IronPulse site directly at `http://<TARGET_IP>:80/`. The public site is the first Apache VirtualHost, so players do not need a hosts entry for the initial visit.

The target-local Chromium reviewer still uses `gym.trytopwn.test` as its origin and resolves the internal names to loopback inside the container. Those mappings are required for the CORS/CSRF and local-only VirtualHost stages; they are not player-side setup.

## Services

| Service | Port | Notes |
|---|---:|---|
| HTTP | TCP/80 | Public IronPulse site; internal virtual hosts are local-only |
| Explicit FTPS | TCP/21 | Requires AUTH TLS and protected data connections |
| FTPS passive data | TCP/60000-60010 | Limited passive range |
| OpenSSH | TCP/22 | Hank password and root public-key authentication |

The FTP certificate is self-signed for ftp.trytopwn.test. Use an FTPS client that supports explicit TLS and trust the certificate for the isolated lab, or disable certificate verification only for this target.

## Developer provenance and runtime boundary

The repository-only [source lock](SOURCE-LOCK.md) records behavior references, exact reused package versions, licenses and reconstruction boundaries. It is not copied into the target image or player-facing Challenge material. The runtime restricts SQL seed data, bootstrap and health-check scripts, reviewer source and Flag seed files; the independent E2E checks these permissions from both www-data and hank.

## Local build

~~~sh
docker build -t ttp-crossfit:local -f labs/crossfit/Dockerfile labs/crossfit
docker run -d --name ttp-crossfit --memory 768m --cpus 2 --pids-limit 256 \
  -p 80:80 -p 21:21 -p 22:22 -p 60000-60010:60000-60010 ttp-crossfit:local
docker inspect -f '{{.State.Health.Status}}' ttp-crossfit
~~~

No player-side hosts mapping is required for the public entry. The target entrypoint adds the internal review hostnames to the container's `/etc/hosts` so its Chromium reviewer can reach the local-only virtual hosts.

## Challenge progression

- **Web — IronPulse Web:** public membership and comment workflows, target-local browser review, credentialed CORS, explicit FTPS and a locally restricted development site. Submit the Web Flag.
- **User — Shift Supervisor:** start from a fresh target at the public HTTP entry, independently complete the Web foothold, inspect provisioning data, recover the ordinary account password offline and retrieve the User Flag over OpenSSH. Submit the cumulative Web + User Flags.
- **Root — Archive Duty:** start from a fresh target at the public HTTP entry, independently complete the Web foothold and SSH credential recovery, then inspect the scheduled newsletter workflow, the real upstream mikehaertl/php-shellcommand 1.6.0 dependency and the privileged message archiver. The archive utility is independently reconstructed and performs real database, filesystem, PRNG and ZIP operations. Submit the cumulative Web + User + Root Flags.

## Acceptance evidence

GitHub Actions [CrossFit independent player E2E #36](https://github.com/10010100111000/AttackBoxModule/actions/runs/48164735877) passed on commit 5e17602. The current acceptance workflow runs the independent non-root player against a fresh isolated target for each Challenge and verifies the cumulative Web → User → Root Flags. The earlier clean-runtime run [#34](https://github.com/10010100111000/AttackBoxModule/actions/runs/48163950912) also passed after temporary root-cron diagnostics were removed:

1. Public business routes and normal form submissions.
2. Target-local Chromium review and credentialed CORS account creation.
3. Explicit FTPS upload into the local development vhost.
4. Second browser review and PHP execution as www-data; Web Flag verified.
5. SHA-512-crypt password recovery and SSH User Flag verification.
6. Newsletter upload and database-controlled recipient insertion.
7. Real php-shellcommand 1.6.0 argument injection as isaac.
8. Root cron archive symlink write, SSH root authentication and Root Flag verification.

The final CI target image measured 404,056,263 bytes (about 385.2 MiB). The final runtime observation was approximately 305 MiB with 152 PIDs under the 1 GiB CI memory limit. The workflow verified the immutable release manifest and progressive Challenge answers. [Lab Writeup consistency #371](https://github.com/10010100111000/AttackBoxModule/actions/runs/48164735253) also passed: all three generated Challenge writeups match the Lab master.

The Lab is one Linux Docker target. Apache/PHP, MariaDB, vsftpd, OpenSSH, cron, Chromium review and the local archive utility share the same target network namespace. There is no privileged container, Docker socket, host mount, host namespace sharing or container escape.

## Release boundary

Content, terminology, difficulty, spoiler review, generated writeups and the independent player path have been checked on the current branch. This review keeps the work on the dedicated audit branch. No Worker deployment, GHCR publication or production rollout is claimed.
