# HackNet — single-container Django Linux Lab

**Status:** Complete. Engineering build, original SQL seed integrity, normal-business HTTP smoke, filesystem boundaries, restart persistence and all five stages of the real player attack path have passed. The full path was verified with a separate Kali AttackBox over a private Docker bridge; the target had no host-published HTTP or SSH ports.

## Source and fidelity

- Reference: [HTB HackNet](https://www.hackthebox.com/machines/hacknet), Linux / Medium.
- Primary technical source: [0xdf — HTB HackNet](https://0xdf.gitlab.io/2026/01/17/htb-hacknet.html).
- The complete original Django project repository was not located. The public source documents the vulnerable `likes()` function, `explore()` cache decorator, database/cache settings, service identity and filesystem permissions. Normal social-network functionality is reconstructed; the vulnerable behavior follows the published source excerpt. Seed account metadata is loaded by the root startup process from a root-only file; the 25 seeded account passwords match the published HackNet dataset, including the original Mikey credential reused for Linux SSH. The 25 seeded users preserve the original IDs 1–25; the SocialUser AUTO_INCREMENT is set to 27 to preserve the observed first player-created ID without shifting any original account. Newly registered players start with `is_hidden=True`, matching the observed player record; the profile editor can explicitly unhide an account. Post #10 is authored by Glitch at the original reference timestamp (10 Feb 2025, 20:09 UTC) and starts with the same nine-user likes set shown in the public reference; Post #14 and Post #15 preserve their published likes sets. Post #23 is authored by DeepDive and is initially liked only by Mikey (account ID 18), whose profile is non-public but not hidden. The player likes Post #23 to render Mikey alongside the injected player account. The release Manifest and Flag seed files are likewise excluded from the runtime application directory.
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

The database listens only on loopback. The target exposes HTTP and SSH only. The real sudo client and `.sudo_as_admin_successful` marker are present, but Mikey is not granted sudo privileges. Application source and settings are root:www-data mode 0755/0644 and readable by Mikey, including the original `sandy` database password; Mikey can connect to the local `hacknet` database. The root-only seed and archive-source directories remain inaccessible. The MySQL-compatible service is bound to loopback and is not published. The player hostname is `hacknet.trytopwn.test`; the Challenge instructions require adding the target IP to the AttackBox hosts file. No HTB `.htb` hostname is used.

## Application behavior

The reconstructed social network provides:
- account registration, sign-in and sign-out (the original weak password policy is preserved, including short passwords);
- real Django admin static assets, the pinned jQuery 3.7.1 distribution and the `/static/icon.png` asset are served, matching the original application's static surface (the admin URL itself is not exposed);
- registration creates hidden-by-default player profiles; users can independently control search visibility and hidden status; profile viewing, editing and real ImageField profile-image uploads (PNG/JPEG/WebP validated with Pillow);
- post creation, all 26 original community posts, Explore feed, keyword search and pagination;
- like/unlike actions, expandable comment threads and the likes fragment;
- contact requests, acceptance, seeded accepted conversations, comments restricted to contacts, and private messages. The initial community preserves 41 original historical messages, 11 original discussion comments, 187 original post likes and the published contact relationships.

The normal business paths are checked through the independent HTTP client in the dedicated workflow, including inbox ordering and unread-message counts. A separate runtime permission check verifies that mikey can read the original Django source/settings and use the local application database, access the intended world-writable cache and own User Flag, but cannot read the root-only seed or Root Flag. The application is not considered complete merely because its routes return HTTP 200. Community seed data is applied once when the database is first initialized; container restarts do not reseed or overwrite player-created posts, likes, comments, messages, contacts or profile changes.

## Vulnerability and privilege boundaries

### Web: Django template injection

The public source shows `SocialNetwork.views.likes()` building HTML from the usernames of users who liked a post, then compiling that string with `engines["django"].from_string()`. A username is therefore treated as Django template source. The template context includes the real QuerySet of users who liked the selected post. The reconstruction preserves this data flow and the real ORM-backed account records.

The endpoint only renders users associated with a particular post. Enumeration therefore requires interacting with multiple posts rather than receiving an artificial global user-list endpoint.

### Linux: FileBasedCache pickle deserialization

The public source shows `explore` decorated with `cache_page(60)` and Django's `FileBasedCache` at `/var/tmp/django_cache`. The cache directory is owned by sandy:www-data with mode 0777, while individual cache files are created with restrictive permissions. The encrypted SQL backups are deliberately world-readable, matching the reference machine; Sandy's home and GPG keyring remain private. The intended boundary is the writable directory entry: mikey can replace a cache filename without being able to edit the existing file's contents. The next cached `/explore` lookup deserializes the replacement under the Gunicorn process identity, sandy.

The cache directory cleanup job runs every five minutes. Cache TTL is 60 seconds. Django stores both its URL-scoped cache Header Registry and page responses as `.djcache` files in the same FileBasedCache directory. The attack targets the real Header Registry filename: preserve the original registry as a non-cache backup, then replace that one directory entry with a correctly formatted FileBasedCache record containing an expiry pickle and a zlib-compressed payload. On the next `/explore` request, FileBasedCache reads the expiry and unpickles the payload under Gunicorn's `sandy` identity. The payload returns `None`, so Django treats the registry as a cache miss, executes the normal view and rewrites the registry. A successful trigger should leave `/explore` returning HTTP 200; a 500 is a failed acceptance result.

### Root: GPG private key and historical SQL snapshots

At first boot, the target generates unique MariaDB service-root and Sandy SSH credentials. The Linux root password, application DB password, 25 seeded account passwords and GPG passphrase retain the published HackNet values. Django settings intentionally expose the original application DB password to Mikey. A real RSA-1024 GPG key is generated with the original rockyou-crackable passphrase. The key is exported in armored form alongside Sandy's GPG keyring, and three encrypted SQL snapshots are generated. The passphrase is held in a root-only startup file and removed after the snapshots are created. The second snapshot contains the original Linux root password in message 50 and the additional Backup checkpoint marker in message 53; the first snapshot contains neither. The third snapshot contains a subsequent message. The password disclosed by the historical SQL diff is reused for Linux root authentication.

The archive snapshots are generated by cloning the real initialized `hacknet` database into a temporary MariaDB database, adding the historical message records, and using `mariadb-dump`; the temporary database is dropped afterward. `backup01` contains the full-schema baseline and 41 original message rows, `backup02` adds messages 47–53 for 48 rows including the root credential and archive checkpoint marker, and `backup03` adds message 54 for 49 rows. The active `hacknet` database does not contain the root-password message. The MariaDB service root password is separate from the reused Linux root password.

## Flag and Challenge mapping

One image is shared by three progressive Challenges and five immutable Flags:

| Stage | Flag location | Challenge use |
|---|---|---|
| Web assessment | `SocialUser.moderation_note` on Mikey's account, exposed by the likes template | Community Portal (Web Security), HackNet Social (Linux Fundamentals) and From Mikey to Root (cumulative) |
| User | `/home/mikey/user.txt` | HackNet Social (Linux Fundamentals) and From Mikey to Root (cumulative) |
| Sandy | `/home/sandy/.local/share/.cache/assessment.marker` | From Mikey to Root (cumulative) |
| Backup analysis | Message 53 in encrypted `backup02.sql.gpg` | From Mikey to Root (cumulative) |
| Root | `/root/root.txt` | From Mikey to Root (cumulative) |

The release contains five checkpoint Flags. The Web marker is a private moderation note persisted in the real SocialUser record and exposed by the vulnerable likes template; the Sandy marker is stored in a private Sandy-owned home-directory metadata file; the backup marker is an additional historical message in encrypted backup02. The User and Root Flags remain in their conventional files. The root-only GPG passphrase file is deleted after the three encrypted SQL backups are created. The active release manifest is `flags/releases/0.2.0.json`; run `python3 scripts/generate_hacknet_release.py --version 0.2.0 --check` from the repository root to verify the immutable values, seed data and Challenge answers.

## Build and local run

```sh
docker build -t hacknet:local labs/hacknet
docker network create hacknet-local
docker run -d --name hacknet --network hacknet-local hacknet:local
docker inspect --format '{{.State.Health.Status}}' hacknet
```

Add `<target-ip> hacknet.trytopwn.test` to the AttackBox `/etc/hosts`, then browse to `http://hacknet.trytopwn.test/`. Do not publish the database port or expose the target services directly to the public Internet.

## Current verification — 2026-12-06

**Build, normal-business HTTP smoke and desktop Chromium acceptance PASS:** [GitHub Actions #49444174164](https://github.com/10010100111000/AttackBoxModule/actions/runs/49444174164) — commit `124b784d8ff84bf1bde670725a64b0d30dc16d04`; image 392,667,258 bytes, 210.4 MiB / 32 PIDs before restart and 186.4 MiB / 27 PIDs after restart.

**Full isolated player-path acceptance PASS:** [GitHub Actions #49444196065](https://github.com/10010100111000/AttackBoxModule/actions/runs/49444196065) — commit `2403813701086821837a8df8c188fe3100a43d80`; the run also verifies the 0.2.0 Manifest against all three Challenge answer lists.

**Main-branch image publication PASS:** [GitHub Actions #47427662482](https://github.com/10010100111000/AttackBoxModule/actions/runs/47427662482). Published `hacknet-latest` and `hacknet-sha-aac697423a21`, digest `sha256:737f60284ab87edb5b9ee47e2b1988532ee2be51f837b9ab6191d7036f68805d`.

- Immutable Flag Manifest, Challenge answers, exact baked User/Root Flag contents, ownership and modes: PASS
- One Debian 12 image build; MariaDB initialization; Django migrations and seed data: PASS
- Nginx, Gunicorn, OpenSSH startup and healthcheck: PASS
- Django admin static assets and local jQuery 3.7.1 asset: PASS
- Anonymous redirects, registration, duplicate-account handling, login/logout, profile editing, empty multipart upload and real ImageField/Pillow avatar upload: PASS
- Avatar media storage uses explicit public-image permissions; Nginx `www-data` can read uploaded images while the container retains its restrictive `umask 077`: PASS
- Desktop Chromium with two isolated browser contexts: registration, login, profile privacy/editing, avatar rendering, post creation, Explore, likes, comments, search, contact request/acceptance, private messaging, unread state, logout and access control: PASS
- Explore's cached personalized like state varies by session Cookie; Alice and Bob do not receive each other's cached state: PASS
- Posts, Explore pagination, search visibility, contact restrictions, comments, private messaging, likes/unlikes: PASS
- Reference seed: 25 original accounts, 26 original posts, 187 likes, 11 comments, 41 historical messages, original contact pairs and first player ID 27: PASS
- Mikey/Sandy file boundaries, Mikey-readable Django source/settings and local database access, real FileBasedCache permissions, Sandy GPG key generation and SHA-1 S2K metadata, original root credential in backup02 only, full-schema SQL backups and GPG self-decryption: PASS
- Container restart, health recovery and player-state persistence (profile edit, post, comment, private message, accepted contacts and Post #23 like): PASS

Measured on the GitHub Actions runner:

| Metric | First startup | After restart |
|---|---:|---:|
| Image | 392,673,002 bytes (about 374.3 MiB) | same |
| Runtime memory | 212.7 MiB | 181.6 MiB |
| PIDs | 32 | 27 |

Runtime versions observed by CI: Nginx 1.22.1, OpenSSH 9.2p1 Debian-2+deb12u10, MariaDB 10.11.19, Django 4.2.16, Gunicorn 22.0.0, mysqlclient 2.2.4 and Pillow 10.4.0. The local jQuery asset is 3.7.1.

Acceptance boundary: the standard build-smoke workflow verifies engineering, normal-business flows, desktop-browser behavior, artifacts, permissions and restart persistence; it does not execute the attack chain. A separate, non-gating acceptance workflow builds a fresh target and runs an independent Kali AttackBox on a private Docker bridge. It verified Web SSTI → Mikey SSH → real Django FileBasedCache/Pickle execution as Sandy → Sandy SSH → GPG private-key recovery with John Jumbo → three SQL snapshot decryption and diff → root SSH. The Explore cache now varies by Cookie to isolate personalized feeds, while the URL-scoped Header Registry remains exploitable; the separate player-path run confirms all five Flags still recover. The target's HTTP/SSH ports were not published to the runner host or the public Internet.

## Manual player-path verification

See [`tests/PLAYER_PATH_VERIFICATION.md`](tests/PLAYER_PATH_VERIFICATION.md) for the five-stage acceptance procedure and [`tests/run_player_path.py`](tests/run_player_path.py) for the portable network-only launcher. The successful isolated run used an independent Kali AttackBox container and destroyed the target and private network after acceptance.

## Acceptance boundary

The separately executed player-path acceptance proved:
1. normal registration, authentication, profile editing, post publishing, search, contact request/acceptance, comments and messaging;
2. real Django template injection through the likes UI, account-data recovery and recovery of the Web checkpoint marker;
3. OpenSSH authentication as mikey and retrieval of the exact User Flag;
4. real FileBasedCache entry replacement by mikey and pickle deserialization under the sandy Gunicorn process identity, followed by Sandy's private checkpoint marker;
5. real GPG private-key hash extraction and offline passphrase recovery, decryption of all three SQL backups, and a diff that reveals both the reused Linux root password and the archive checkpoint marker;
6. OpenSSH root authentication and retrieval of the exact Root Flag;
7. versioned Flag/Challenge consistency, image build, startup health, restart recovery, image size, runtime memory and PIDs.

Player-path validation used an independent unprivileged Kali client and only the target's HTTP, SSH and SFTP services. It did not use `docker exec`, target filesystem mounts, direct target database reads, image-layer inspection for Flag retrieval, hardcoded answers in place of player operations, or test-only endpoints. Worker deployment remains outside this Lab's scope.
