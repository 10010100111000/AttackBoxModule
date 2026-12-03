# HackNet — single-container Django Linux Lab

**Status:** Initial application and target-runtime implementation is in progress. The dedicated real-player E2E has not yet passed; do not mark this Lab complete or merge it until the workflow proves both Flag stages.

## Source and fidelity

- Reference: [HTB HackNet](https://www.hackthebox.com/machines/hacknet), Linux / Medium.
- Primary technical source: [0xdf — HTB HackNet](https://0xdf.gitlab.io/2026/01/17/htb-hacknet.html).
- The complete original Django project repository was not located. The public source documents the vulnerable `likes()` function, `explore()` cache decorator, database/cache settings, service identity and filesystem permissions. Normal social-network functionality is reconstructed; the vulnerable behavior follows the published source excerpt. Seed credentials are loaded by the root startup process from a root-only file and are not copied into the application tree. The release Manifest and Flag seed files are likewise excluded from the runtime application directory.
- Original observations and compatibility deviations are recorded in `source-lock.json`. In particular, the exact Django, Python and MySQL Server versions are not reported publicly. This implementation fixes Django 4.2.16 and uses Debian 12 MariaDB 10.11 as a real MySQL-compatible server. That is a disclosed compatibility choice, not a claim about the original database server.
- The vulnerable Web path uses Django's actual template engine and QuerySet. The cache path uses Django's actual FileBasedCache and Python pickle. No fake evaluator, test endpoint, mock database or Jinja2 substitution is used.

## One-target topology

```
One Debian 12 Docker target
  TCP/80  Nginx -> Gunicorn 22.0.0 -> Django 4.2.16
  TCP/22  OpenSSH -> mikey / sandy / root
  loopback:3306  MariaDB 10.11 (MySQL-compatible; not published)
  local     Django FileBasedCache, GPG keyring and encrypted SQL backups
```

The database listens only on loopback. The target exposes HTTP and SSH only. Application source and settings are root:www-data with directories mode 0750 and files mode 0640, so the initial mikey account cannot read the Django database credentials or root-only seed/archive material. The MySQL-compatible service is bound to loopback and is not published. The player hostname is `hacknet.trytopwn.test`; the Challenge instructions require adding the target IP to the AttackBox hosts file. No HTB `.htb` hostname is used.

## Application behavior

The reconstructed social network provides:
- account registration, sign-in and sign-out;
- profile viewing, editing, visibility controls and real ImageField profile-image uploads (PNG/JPEG/WebP validated with Pillow);
- post creation, Explore feed, keyword search and pagination;
- like/unlike actions and the likes fragment;
- contact requests, acceptance, comments restricted to contacts, and private messages.

The normal business paths are checked through the independent HTTP client in the dedicated workflow. A separate runtime permission check verifies that mikey can access the intended world-writable cache and own User Flag, but cannot read application settings, database secrets, the root-only seed or the Root Flag. The application is not considered complete merely because its routes return HTTP 200.

## Vulnerability and privilege boundaries

### Web: Django template injection

The public source shows `SocialNetwork.views.likes()` building HTML from the usernames of users who liked a post, then compiling that string with `engines["django"].from_string()`. A username is therefore treated as Django template source. The template context includes the real QuerySet of users who liked the selected post. The reconstruction preserves this data flow and the real ORM-backed account records.

The endpoint only renders users associated with a particular post. Enumeration therefore requires interacting with multiple posts rather than receiving an artificial global user-list endpoint.

### Linux: FileBasedCache pickle deserialization

The public source shows `explore` decorated with `cache_page(60)` and Django's `FileBasedCache` at `/var/tmp/django_cache`. The cache directory is owned by sandy:www-data with mode 0777, while individual cache files are created with restrictive permissions. The encrypted SQL backups are deliberately world-readable, matching the reference machine; Sandy's home and GPG keyring remain private. The intended boundary is the writable directory entry: mikey can replace a cache filename without being able to edit the existing file's contents. The next cached `/explore` lookup deserializes the replacement under the Gunicorn process identity, sandy.

The cache directory cleanup job runs every five minutes. Cache TTL is 60 seconds. The dedicated E2E will prime the same authenticated `/explore` cache key before replacing the directory entry and triggering the read.

### Root: GPG private key and historical SQL snapshots

At first boot, the target generates unique database, Mikey SSH, Sandy SSH, Linux root and Django signing secrets. A random lowercase English word is selected from the Debian wamerican dictionary to protect a real RSA-1024 GPG key. The key is exported in armored form alongside sandy's GPG keyring, and three encrypted SQL snapshots are generated. No login password or GPG passphrase is stored as a Docker build argument, image environment variable, application source value or seed JSON field. The key is exported in armored form alongside sandy's GPG keyring. The second snapshot contains a later private message disclosing that target instance's Linux root password; the first snapshot does not. The third snapshot contains a subsequent message. The password disclosed by the historical SQL diff is reused for Linux root authentication.

The archive snapshots are generated from a temporary MariaDB database using `mariadb-dump`; the temporary database is dropped afterward. The active `hacknet` database does not contain the root-password message. The MariaDB service root password is separate from the reused Linux root password.

## Flag and Challenge mapping

One image is shared by two Challenges and two immutable Flags:

| Stage | Flag location | Challenge use |
|---|---|---|
| User | `/home/mikey/user.txt` | Web Security Challenge and integrated Linux Challenge |
| Root | `/root/root.txt` | Integrated Linux Challenge |

The intermediate sandy execution identity does not receive an artificial third Flag. The per-instance GPG passphrase file is deleted after the encrypted recovery archive is created. The release manifest is `flags/releases/0.1.0.json`; run `python3 scripts/generate_hacknet_release.py --version 0.1.0` from the repository root to verify/synchronize the image seeds and Challenge answers.

## Build and local run

```sh
docker build -t hacknet:local labs/hacknet
docker network create hacknet-local
docker run -d --name hacknet --network hacknet-local hacknet:local
docker inspect --format '{{.State.Health.Status}}' hacknet
```

Add `<target-ip> hacknet.trytopwn.test` to the AttackBox `/etc/hosts`, then browse to `http://hacknet.trytopwn.test/`. Do not publish the database port or expose the target services directly to the public Internet.

## Current verification — 2026-12-04

The dedicated build and normal-business smoke workflow passed on commit ccb2a4ee85f0ec519576605981ce61970c353f08:

- [GitHub Actions #47182103015](https://github.com/10010100111000/AttackBoxModule/actions/runs/47182103015) — PASS
- Immutable Flag Manifest and Challenge answer mapping: PASS
- Python syntax and source-lock JSON validation: PASS
- One Debian 12 target image build: PASS
- MariaDB initialization, Django migrations and seed data: PASS
- Nginx/Gunicorn/SSH startup and healthcheck: PASS
- Normal registration, login, profile, posts, search, contacts, comments, messages, likes and Explore: PASS
- Container restart and health recovery: PASS

Measured on the GitHub Actions runner:

| Metric | First startup | After restart |
|---|---:|---:|
| Image | 491,001,059 bytes (about 468.3 MiB) | same |
| Runtime memory | 188.3 MiB | 171.9 MiB |
| PIDs | 29 | 26 |

Runtime versions observed by CI: Nginx 1.22.1, OpenSSH 9.2p1 Debian-2+deb12u10, MariaDB 10.11.19, Django 4.2.16, Gunicorn 22.0.0 and mysqlclient 2.2.4.

Important boundary: this is engineering and ordinary-business smoke evidence only. The real SSTI to mikey SSH to FileBasedCache/Pickle to sandy to GPG/SQL backup to Linux root attack chain has not yet passed dedicated player-path E2E. The Lab remains in progress and must not be merged or described as complete until both Flag stages are proven through real exploitation.
## Acceptance boundary

The full-chain player-path E2E workflow (still pending implementation and acceptance) must prove:
1. normal registration, authentication, profile editing, post publishing, search, contact request/acceptance, comments and messaging;
2. real Django template injection through the likes UI, account-data recovery and OpenSSH authentication as mikey, obtaining the exact User Flag;
3. real FileBasedCache entry replacement by mikey and pickle deserialization under the sandy Gunicorn process identity;
4. real GPG private-key hash extraction and offline passphrase recovery, decryption of all three SQL backups, and a diff that reveals the reused Linux root password;
5. OpenSSH root authentication and retrieval of the exact Root Flag;
6. versioned Flag/Challenge consistency, image build, startup health, restart recovery, image size, runtime memory and PIDs.

When implemented, the full-chain workflow must use an independent unprivileged HTTP/SSH client. The current build-smoke workflow does not yet test the vulnerability chain. The full-chain workflow must not use `docker exec`, target filesystem mounts, direct target database reads, image-layer inspection for Flag retrieval, hardcoded answers in place of player operations, or test-only endpoints. Worker deployment is outside this Lab's scope.
