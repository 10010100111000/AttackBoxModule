# HTB Health — single-container reconstruction

**Status:** implementation in progress on lab/htb-health. This is an independent reconstruction for TryToPwn, not an official HTB image or a redistribution of the original VM.

## Source evidence

The original target and attack path are cross-checked against:

- [7Rocky — HTB Health](https://7rocky.github.io/en/htb/health/) — service fingerprints, webhook behavior, internal Gogs version, SQL injection, Gogs user fields, password recovery, Laravel routes/controllers, database schema and root-run scheduler.
- [Lux-Sit — HTB Health](https://alpharivs.github.io/htb_writeups/health/) — original web form behavior, redirect-based SSRF, Gogs SQLite query shape and task processing.
- [Eric Hogue — HTB Health](https://erichogue.ca/2023/01/HTB/Health) — cron scheduler, task model and local-file read through the root-run callback.
- [Gogs v0.5.5 release](https://github.com/gogs/gogs/releases/tag/v0.5.5) — upstream application release used by the original target.

The original Laravel application source is not available as a complete public upstream repository. Public writeups expose relevant route/controller/model code and rendered pages. Therefore the Laravel business application will be independently reconstructed from those observed behaviors using the real Laravel framework; it will not be described as recovered original source. The Gogs service will use the authentic upstream v0.5.5.1010 Beta binary, not a mock implementation.

## Original target facts

| Surface | Source-supported observation |
|---|---|
| Public HTTP | Apache 2.4.29 on Ubuntu 18.04; page title HTTP Monitoring Tool |
| SSH | OpenSSH 7.6p1 Ubuntu 4ubuntu0.7 |
| Internal service | Gogs 0.5.5.1010 Beta on TCP 3000; filtered from the external network |
| Gogs database | SQLite; vulnerable search endpoints include /api/v1/users/search and /api/v1/repos/search |
| Gogs account | The remote SQLi disclosure identifies susanne; the user record contains name, passwd, and salt |
| Laravel database | MySQL 5.7; tasks stores webhook URL, monitored URL, schedule and error-only mode |
| User | susanne, with password reuse between the recovered Gogs credential and SSH |
| Root mechanism | Root executes Laravel artisan schedule:run; scheduled tasks call HealthChecker::check(), which reads monitoredUrl with PHP file_get_contents() and POSTs the result to webhookUrl |

### Verified attack mechanics

1. The public monitor accepts a monitored URL and a webhook callback URL. The normal Test action checks immediately; Create persists a task and provides a UUID-backed detail page; Delete removes the task.
2. Laravel's SafeUrlRule blocks selected private/loopback ranges at input validation. A player-controlled HTTP redirect is followed by the server-side fetch, reaching the internal Gogs service on 127.0.0.1:3000.
3. Gogs 0.5.5.1010 Beta exposes a UNION-based SQL injection in its user/repository search API. The original path extracts the SQLite user record's password hash and salt. The hash is Gogs' PBKDF2-based password hash, not a fabricated token.
4. The recovered password is reused by the real Linux account susanne, allowing ordinary SSH access and retrieval of the User Flag.
5. The Laravel .env exposes credentials for the real local MySQL database. The user can modify a task row after creation, bypassing the web form's URL validation.
6. Root's scheduled Laravel task invokes the same real HealthChecker. Setting the task's monitored path to a root-only file causes the root-run scheduler to return that file's contents to the chosen webhook callback. The original path retrieves root's SSH private key, which is then used for ordinary root SSH access.

**Important distinction:** this is not the Cronos writable-Artisan-file vulnerability. Health's root path is the database-backed scheduled task plus privileged PHP local-file read described above.

## Reproduction architecture

One published target image and one target container:

| Component | Planned implementation |
|---|---|
| Base | Debian 12 slim; one container, no privileged mode |
| Web | Apache + PHP 8.2 + a pinned Laravel 9 application |
| Database | MariaDB 10.11, local-only; Laravel task schema and credentials |
| Internal Git service | Authentic Gogs v0.5.5.1010 Beta, bound to loopback TCP 3000 |
| SSH | OpenSSH, TCP 22; real susanne and root accounts |
| Scheduler | Real cron invoking Laravel artisan schedule:run as root |
| Runtime | Multi-stage build, production Composer dependencies only, health check |
| Attack testing | Independent temporary attacker/client container; never included in the published target image |

The newer base/runtime package versions are a declared Docker portability deviation from the Ubuntu 18.04 host. The vulnerable application logic, Gogs release, SQLite SQLi, task persistence, scheduler privilege boundary and file-read mechanism must remain real and independently exercised. Any additional deviation discovered during implementation will be recorded here rather than presented as an original-machine fact.

## Challenge and Flag plan

The original machine has User and Root Flags. TryToPwn may add a focused Web objective only if it can be attached to a genuine, normally created Gogs business record and retrieved through the original SQL injection. The current design candidate is a private Gogs repository metadata record; it must be created through the real Gogs data model and remain inaccessible through ordinary unauthenticated browsing. This is a clearly documented training addition, not an original HTB Flag.

Provisional structure:

- Health Web — redirect-based SSRF into Gogs and SQL injection; one Web Flag from a private Gogs record, if the genuine record path is validated.
- Health User — recovered Gogs credential reused for SSH; original User Flag.
- Health Root — database task modification plus root scheduler local-file read; original Root Flag.
- Health — integrated Challenge reusing the verified stages above.

Do not create an artificial route, fake SQLi response, test-only endpoint or synthetic vulnerability to make the Web Flag available. If the private repository record cannot be created and reached faithfully, retain the original two Flags rather than weakening authenticity.

All Flags will be generated in an immutable release manifest at authoring/CI time, copied into the real target data locations, and synchronized to every Challenge answer. No runtime randomization or Worker injection.

## Acceptance gates

### Normal application behavior

- Home page, CSS/JS and all visible links load.
- The real webhook form validates required fields and URL syntax.
- Test performs a real fetch and sends a real JSON POST callback without persisting a task.
- Create persists a task and opens its UUID detail page.
- Delete removes the selected task and returns to the home page.
- Validation failures and missing UUIDs return appropriate errors/feedback.
- Gogs' real login/install and normal landing pages work internally; the service is not externally published.

### Exploit and privilege boundaries

- Redirect SSRF reaches the real loopback Gogs service; direct blocked loopback input remains rejected.
- SQLi is exercised against the authentic Gogs search endpoint and actual SQLite database.
- Gogs hash/salt are recovered through the SSRF response and the recovered credential is proven by a real Gogs/SSH authentication path.
- SSH obtains the real susanne User Flag.
- The user connects to the real MySQL service with application credentials and modifies a task created through the normal Web form.
- The root scheduler, running as root, performs the real scheduled callback and discloses the root SSH key through the user-selected webhook receiver.
- Root SSH obtains the real Root Flag.

CI must use one target container and a separate unprivileged attacker/client. It must not read the target filesystem, database files, image layers, Flag manifest or container internals to simulate a player result. Every distinct open Flag stage must pass real network E2E before merge. A normal business smoke or health check is not a substitute.

## Current implementation checklist

- [x] Verify the original service and attack-path evidence from independent public writeups.
- [x] Create the dedicated lab/htb-health branch from current main.
- [ ] Pin and verify the Gogs binary checksum, runtime compatibility and exact version.
- [ ] Build the real Laravel monitoring application and complete normal webhook workflows.
- [ ] Reproduce the real Gogs SQLite database, account and SQL injection behavior.
- [ ] Reproduce SSH credential reuse and the root-run Laravel scheduler path.
- [ ] Add immutable Flags, Challenge documents and the single Lab writeup master.
- [ ] Add normal-business CI and independent per-stage real exploitation E2E.
- [ ] Measure image size, startup time and runtime memory; review all changed files.
- [ ] Open one complete PR only after the Lab is ready; merge only with all open-stage E2E green.

No Worker deployment or platform-side work is included.
