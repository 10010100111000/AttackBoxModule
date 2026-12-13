# Yummy — TryToPwn Lab


## Source and attribution

- Source and reuse decisions: [SOURCE-LOCK.md](SOURCE-LOCK.md)
- The complete application repository and dependency lockfile were not available. The Flask backend is reconstructed from verified application behavior and documented route semantics.

## Target topology

One Linux Docker image and one container:

| Service | Listener | Purpose |
|---|---|---|
| Caddy 2.8.4 | TCP/80 | Public HTTP reverse proxy; accepts the assigned target IP without a custom Host mapping |
| Flask / Gunicorn | 127.0.0.1:3000 | Restaurant reservation application |
| MySQL 8.0.46 | 127.0.0.1:3306 | Users and reservations; FILE and multi-statement behavior |
| OpenSSH | TCP/22 | qa and dev account stages |
| cron | local | MySQL and www-data scheduled jobs |

Player access: use the platform-assigned target IP over HTTP on TCP/80. Caddy accepts the IP directly; no custom hostname or hosts-file entry is required. The old yummy.trytopwn.test name remains an optional test alias only.

No Docker socket, privileged mode, host bind mount, nested virtualization, multi-container dependency, host root or container escape is used.

## Seeded application data

The initialization SQL inserts four representative reservations, three staff-only handover notes, two contact messages and two public journal comments. The inserts use fixed primary keys and are idempotent across container restarts. Customer accounts are still created through the public registration flow. The third staff note contains the database-backed Web Challenge Flag; it is not exposed by a normal application page. SQL export results are written to `/data/web-exports`, a dedicated directory with a default ACL that grants the web worker read-only access to newly created files without granting access to the MySQL data directory.

## Reconstructed attack path

1. Enumerate the restaurant site and account/reservation flows. The authenticated ICS export route has a path traversal in the second /export/<path:filename> request; it exposes application files and the Web marker.
2. Read the Flask source and recover the RSA signing weakness. The token exposes a modulus with a prime factor generated from the 2^19–2^20 range; factorization permits a valid RS256 administrator token.
3. Use the administrator reservation sort parameter's SQL injection. The seeded staff_notes table contains a private database record; MySQL multi-statement execution and FILE privilege allow the note to be exported to a temporary file and read through the same HTTP file-read primitive.
4. For the comprehensive Linux path, use the same SQL injection and MySQL FILE capability to write a fixer into the scheduled-script directory. The MySQL cron monitor executes it as mysql, establishing the database-service Linux identity.
5. The writable backup script is executed by cron as www-data. Read the QA testing repository's Mercurial history to recover the previous credential and authenticate as qa.
6. The qa sudo rule permits hg pull as dev. A trusted hook in a caller-controlled repository runs as dev.
7. The dev sudo rsync rule permits copying a caller-supplied file into /opt/app as root while preserving ownership and mode. The Root Flag is under /root.

The cron jobs are scheduled execution, not a Web request race condition. This Lab must not claim Race Conditions coverage.

## Flag marker files and grading

Release manifest: flags/releases/0.1.0.json

| Marker | Storage location | Access boundary | Player-facing use |
|---|---|---|---|
| Web | `/opt/app/flags/web.txt` | Readable by `www-data`; not served as a static asset | Web Challenge: calendar-export Path Traversal |
| Database | `yummy_db.staff_notes.note` (seed record `note_id=9003`) | Retrieved through administrator SQL injection and MySQL FILE export | Web Challenge: database Flag |
| MySQL service marker | `/var/lib/mysql/mysql.txt` | Readable by the `mysql` Linux user | Internal full-chain acceptance only; not a separate player objective |
| User | `/home/qa/user.txt` | `qa` | User Flag in the comprehensive Linux Challenge |
| Root | `/root/root.txt` | `root` | Root Flag in the comprehensive Linux Challenge |

The Web marker is intentionally outside normal HTTP routes and is not served as a static asset. Its exact path is not disclosed in the Web Challenge.

## Player-facing Challenge scope

| Challenge | Category | Graded objectives | Required environment |
|---|---|---|---|
| `yummy-web` | Web Security | Web Flag and Database Flag | HTTP requests and local analysis tools; no SSH or target shell |
| `yummy` | Linux Privilege Escalation | User Flag and Root Flag | Full attack path from the initial target state |

Both Challenges start independently from the initial state of the same Lab; neither requires the learner to complete the other Challenge first.

The Web Challenge covers the HTTP-driven Web path: calendar-export Path Traversal, JWT signing-key recovery, administrator SQL injection and retrieval of a seeded database record through MySQL FILE export. It ends after the database Flag is recovered; it does not require the cron-to-mysql execution stage, SSH or an interactive Linux shell. The comprehensive Challenge follows the original HTB objectives: obtain the ordinary Linux user Flag, then obtain the Root Flag. It includes its own Web foothold and subsequent host-side attack path; it does not depend on progress or credentials from the Web Challenge.

## Reconstruction differences and limits

- The original source snippets show Ubuntu 24.04.1 and OpenSSH 9.6p1 Ubuntu 3ubuntu13.5, but do not identify exact Caddy, Flask, PyJWT, PyMySQL, ICS, PyCryptodome, cryptography, SymPy or MySQL versions. Those packages are pinned for this reconstruction; do not treat them as confirmed original versions.
- MySQL 8.0.46 (Noble server package 8.0.46-0ubuntu0.24.04.6; client package 8.0.46-0ubuntu0.24.04.6) is a historically aligned Ubuntu Noble package pin, not a verified original Yummy package version. MariaDB is intentionally not substituted. The reconstruction uses a dedicated `/data/web-exports` directory with a default ACL for `www-data`; exported files are readable by the web worker while the MySQL data directory and protected service marker remain inaccessible.
- The original dbmonitor uses systemctl. This single-container reconstruction has no systemd; it uses mysqladmin ping while preserving the status-file gate and mysql execution identity.
- The original monitor selects the newest fixer-v* script. The reconstruction preserves that version-selection behavior while replacing systemctl with mysqladmin ping because the container does not run systemd.
- The original table-cleanup SQL was not fully available in the public source. The reconstruction only removes reservations older than 365 days.
- The Flask process uses one Gunicorn worker with threads because the original export behavior depends on a process-global temporary-directory variable.
- The AppArmor service is not started inside the container. The host container runtime's confinement remains in force; do not disable host AppArmor or run the container unconfined to make file writes work.

## Normal Web behavior acceptance

| Route / action | Expected behavior | Current verification |
|---|---|---|
| /, /about, /menu, /reservation, /blog, /blog/story, /contact | Render the restaurant pages and local static assets | PASS — CI #47872733620 |
| POST /book | Persist a reservation in MySQL | PASS — CI #47872733620 |
| POST /register and POST /login | Create a customer and issue an RS256 cookie | PASS — CI #47753282123 |
| /dashboard | Show only the authenticated customer's reservations | PASS — CI #47753282123 |
| /reminder/<id> and /export/<path> | Generate and download a real ICS file; verify player-side export traversal | PASS — CI #47753282123
| POST /contact | Persist a contact message | PASS — CI #47753282123 |
| POST /blog/comment | Persist a journal comment and display it on the story page | PASS — CI #47753282123 |
| /admindashboard | Redirect unauthenticated users; show reservations to administrator role | Anonymous redirect and forged RS256 administrator access PASS — CI #47753282123

## Player-side acceptance status

| Stage | Evidence | Status |
|---|---|---|
| Authenticated reservation export traversal | Reads the Web Flag and compares it with the release manifest through Caddy and Flask | PASS — CI #47753282123 |
| RSA weak-factor recovery | Factors the live token modulus and recovers the private signing key | PASS — CI #47753282123 |
| RS256 administrator forgery | Signs a new administrator token and accesses the real admin dashboard | PASS — CI #47753282123 |
| Administrator SQL injection and MySQL FILE write | Player HTTP request writes real MySQL OUTFILE files into the cron scripts directory | PASS — CI #47872733620 |
| MySQL scheduled fixer execution | Cron executes the written fixer as mysql; MySQL Flag retrieved and compared | PASS — CI #47872733620 |
| Mercurial revlog credential recovery, QA SSH and User Flag | Player-side file read, real SSH login and Flag comparison | PASS — CI #47753282123 |
| QA-to-dev Mercurial hook | Hook runs as dev after the permitted hg pull | PASS — CI #47753282123 |\n| dev sudo rsync root-write primitive | Benign file copied into /opt/app with root:root ownership | PASS — CI #47753282123 |\n| rsync SetUID preservation and Root Flag | Setuid shell runs as UID 0 and retrieves the exact Root Flag | PASS — CI #47872733620 |

## Build and smoke test

From the repository root, build the target:

    docker build -f labs/yummy/Dockerfile -t trytopwn/yummy:0.1.0 labs/yummy

Run locally:

    docker run --rm --name yummy -p 18080:80 -p 18022:22 trytopwn/yummy:0.1.0

Run the normal-business smoke test from the repository root:

    BASE_URL=http://127.0.0.1:18080 bash labs/yummy/tests/smoke.sh

## CI evidence

- [Final Yummy PR validation #47884892789](https://github.com/10010100111000/AttackBoxModule/actions/runs/47884892789) passed the image build, health, curriculum/Challenge consistency, normal restaurant workflows, MySQL FILE capability, four-stage independent player path, service/permission boundaries and scheduled backup.
- [Main-branch GHCR publication #47885665334](https://github.com/10010100111000/AttackBoxModule/actions/runs/47885665334) published `ghcr.io/10010100111000/attackbox-labs:yummy-latest` and `ghcr.io/10010100111000/attackbox-labs:yummy-sha-6bd7c9c2e57a`; digest: `sha256:3e46261746858ccd64a205a0e2740be3414f669ac88a318d341ff968b85f8914`.
- The normal pages, registration/login, booking, customer dashboard, real ICS download, contact form and journal comments are verified by the independent HTTP smoke test.
- The independent player-side Web path is verified: authenticated export traversal reads the Web Flag, RSA factorization recovers the signing key, and a forged RS256 administrator token is accepted by the real application. The Web-to-QA-to-dev path is now independently verified, and the sudo rsync rule can place a root-owned file in /opt/app. The full Linux player path is verified through HTTP SQLi/FILE write, mysql cron execution, www-data backup execution, Mercurial credential recovery, QA SSH, dev hook and sudo rsync SetUID preservation. The independent Web Challenge acceptance separately verifies the Web and Database Flags; the Linux path verifies User and Root.
