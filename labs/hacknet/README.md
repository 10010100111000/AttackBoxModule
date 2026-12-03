# HackNet — single-container Django Linux Lab

**Status:** Engineering build, normal-business smoke, filesystem-boundary checks and restart verification pass. The complete player path still requires manual stage verification. Per project CI policy, CI does not execute the full attack chain; do not merge or mark this Lab complete until the player path has been independently verified.

## Source and fidelity

- Reference: [HTB HackNet](https://www.hackthebox.com/machines/hacknet), Linux / Medium.
- Primary technical source: [0xdf — HTB HackNet](https://0xdf.gitlab.io/2026/01/17/htb-hacknet.html).
- The complete original Django project repository was not located. The public source documents the vulnerable `likes()` function, `explore()` cache decorator, database/cache settings, service identity and filesystem permissions. Normal social-network functionality is reconstructed; the vulnerable behavior follows the published source excerpt. Seed account metadata is loaded by the root startup process from a root-only file; per-instance account passwords are generated at first boot and are not stored in the seed JSON or application tree. The 25 seeded users occupy IDs 2–26, so the first player-created account receives ID 27 as in the reference flow. Post #10 is authored by Glitch and starts with the same nine-user likes set shown in the public reference; Mikey is discovered by enumerating likes across the other posts, not from Post #10 alone. The release Manifest and Flag seed files are likewise excluded from the runtime application directory.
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

The database listens only on loopback. The target exposes HTTP and SSH only. The application root is traversable so mikey can reach the intentionally readable encrypted backups; application subdirectories are root:www-data mode 0750 and files mode 0640, so mikey cannot read Django settings or database credentials. The root-only seed and archive-source directories are also inaccessible. The MySQL-compatible service is bound to loopback and is not published. The player hostname is `hacknet.trytopwn.test`; the Challenge instructions require adding the target IP to the AttackBox hosts file. No HTB `.htb` hostname is used.

## Application behavior

The reconstructed social network provides:
- account registration, sign-in and sign-out;
- real Django admin static assets and the pinned jQuery 3.7.1 distribution are served, matching the original application's static surface (the admin URL itself is not exposed);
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

The cache directory cleanup job runs every five minutes. Cache TTL is 60 seconds. During player verification, the same authenticated `/explore` cache key must be primed before replacing its directory entry and triggering the read.

### Root: GPG private key and historical SQL snapshots

At first boot, the target generates unique database, Mikey SSH, Sandy SSH, Linux root and Django signing secrets. A random lowercase English word is selected from the Debian wamerican dictionary to protect a real RSA-1024 GPG key. The key is exported in armored form alongside sandy's GPG keyring, and three encrypted SQL snapshots are generated. The crackable GPG passphrase preserves the original rockyou recovery path; it is kept in a root-only runtime file and removed after the snapshots are created. Login, database and Linux root passwords remain per-instance. The second snapshot contains a later private message disclosing that target instance's Linux root password; the first snapshot does not. The third snapshot contains a subsequent message. The password disclosed by the historical SQL diff is reused for Linux root authentication.

The archive snapshots are generated by cloning the real initialized `hacknet` database into a temporary MariaDB database, adding the historical message records, and using `mariadb-dump`; the temporary database is dropped afterward. `backup01` contains the baseline database, `backup02` adds messages 47–52 including the root credential, and `backup03` adds message 53. The active `hacknet` database does not contain the root-password message. The MariaDB service root password is separate from the reused Linux root password.

## Flag and Challenge mapping

One image is shared by two Challenges and two immutable Flags:

| Stage | Flag location | Challenge use |
|---|---|---|
| User | `/home/mikey/user.txt` | Web Security Challenge and integrated Linux Challenge |
| Root | `/root/root.txt` | Integrated Linux Challenge |

The intermediate sandy execution identity does not receive an artificial third Flag. The root-only GPG passphrase file is deleted after the three encrypted SQL backups are created. The release manifest is `flags/releases/0.1.0.json`; run `python3 scripts/generate_hacknet_release.py --version 0.1.0` from the repository root to verify/synchronize the image seeds and Challenge answers.

## Build and local run

```sh
docker build -t hacknet:local labs/hacknet
docker network create hacknet-local
docker run -d --name hacknet --network hacknet-local hacknet:local
docker inspect --format '{{.State.Health.Status}}' hacknet
```

Add `<target-ip> hacknet.trytopwn.test` to the AttackBox `/etc/hosts`, then browse to `http://hacknet.trytopwn.test/`. Do not publish the database port or expose the target services directly to the public Internet.

## Current verification — 2026-12-04

The latest build and normal-business smoke workflow passed on commit b75879cb6cb3aff8862bc01149aec5b716fa25f3:

- [GitHub Actions #47189487591](https://github.com/10010100111000/AttackBoxModule/actions/runs/47189487591) — PASS
- Immutable Flag Manifest and Challenge answer mapping: PASS
- Python syntax and source-lock JSON validation: PASS
- One Debian 12 target image build: PASS
- MariaDB initialization, Django migrations and seed data: PASS
- Nginx/Gunicorn/SSH startup and healthcheck: PASS
- Normal registration, login, profile editing, ImageField upload, posts, search, contacts, comments, messages, likes and Explore: PASS
- Per-user file boundaries, readable encrypted backups, private Sandy home/GPG material, cache permissions and Sandy account unlock: PASS
- Container restart and health recovery: PASS

Measured on the GitHub Actions runner:

| Metric | First startup | After restart |
|---|---:|---:|
| Image | 389,618,001 bytes (about 371.6 MiB) | same |
| Runtime memory | 190.4 MiB | 174.3 MiB |
| PIDs | 30 | 27 |

Runtime versions observed by CI: Nginx 1.22.1, OpenSSH 9.2p1 Debian-2+deb12u10, MariaDB 10.11.19, Django 4.2.16, Gunicorn 22.0.0 and mysqlclient 2.2.4.

Important boundary: this is engineering and ordinary-business smoke evidence only. The real SSTI to mikey SSH to FileBasedCache/Pickle to sandy to GPG/SQL backup to Linux root player path has not yet been independently verified end to end. CI deliberately stops at engineering, normal-business and permission checks; it does not execute the full attack chain. The Lab remains in progress and must not be merged or described as complete until both Flag stages are proven through real exploitation.
## Latest engineering CI evidence — 2026-12-04

**PASS** [GitHub Actions #47189487591](https://github.com/10010100111000/AttackBoxModule/actions/runs/47189487591) — commit `b75879cb6cb3aff8862bc01149aec5b716fa25f3`

- Flag Manifest and Challenge answers match the exact User/Root Flag files baked into the image; file owners and modes are checked
- One Debian 12 image builds and starts; MariaDB, Django, Nginx, Gunicorn and OpenSSH pass health checks
- Normal business smoke includes registration, login, profile editing, real ImageField/Pillow upload, posts, search, contacts, comments, messages, likes and Explore
- Runtime permission checks prove mikey can read the User Flag and encrypted SQL backups, write the cache directory, and cannot read root/database secrets, Django settings, Sandy's GPG key or armored GPG key export
- Container restart and health recovery pass

Measured on the GitHub Actions runner:

| Measurement | First start | After restart |
|---|---:|---:|
| Memory | 190.4 MiB | 174.3 MiB |
| PIDs | 29 | 27 |

Image size: 389,618,001 bytes (about 371.6 MiB). These are CI container measurements, not a production Worker benchmark.

## Acceptance boundary

Manual player-path verification (not automated in CI) must prove:
1. normal registration, authentication, profile editing, post publishing, search, contact request/acceptance, comments and messaging;
2. real Django template injection through the likes UI, account-data recovery and OpenSSH authentication as mikey, obtaining the exact User Flag;
3. real FileBasedCache entry replacement by mikey and pickle deserialization under the sandy Gunicorn process identity;
4. real GPG private-key hash extraction and offline passphrase recovery, decryption of all three SQL backups, and a diff that reveals the reused Linux root password;
5. OpenSSH root authentication and retrieval of the exact Root Flag;
6. versioned Flag/Challenge consistency, image build, startup health, restart recovery, image size, runtime memory and PIDs.

Manual verification must use an independent unprivileged HTTP/SSH client. The current build-smoke workflow intentionally does not test the full vulnerability chain, in accordance with the project CI boundary. Manual player-path validation must not use `docker exec`, target filesystem mounts, direct target database reads, image-layer inspection for Flag retrieval, hardcoded answers in place of player operations, or test-only endpoints. Worker deployment is outside this Lab's scope.
