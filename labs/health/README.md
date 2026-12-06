# HTB Health — single-target reconstruction

**Status:** complete single-target implementation; original normal-business, player-side three-Flag chain and consolidated desktop Chromium frontend acceptance all pass. Original acceptance: [CI #47169934468](https://github.com/10010100111000/AttackBoxModule/actions/runs/47169934468). Desktop browser, normal-business and full player-side Web-to-Root revalidation on `audit/main-frontend-review`: [CI #47684062468](https://github.com/10010100111000/AttackBoxModule/actions/runs/47684062468). Merged to `main` via [PR #198](https://github.com/10010100111000/AttackBoxModule/pull/198). Main-branch GHCR publication passed in [CI #47170630506](https://github.com/10010100111000/AttackBoxModule/actions/runs/47170630506). Published `ghcr.io/10010100111000/attackbox-labs:health-latest` and immutable tag `ghcr.io/10010100111000/attackbox-labs:health-sha-b419b2fe010d` (digest `sha256:ff7d24448ad867a5bb6fc765c0839c3e1e94329c11567a24af326b73d5b411ac`). The active production queue remains Conversor Root closeout.

## Original machine and implementation scope

Health is an HTB Linux / Medium machine. The original exposes HTTP on TCP 80 and SSH on TCP 22. Gogs 0.5.5.1010 Beta listens on TCP 3000 but is filtered from the player's network; the Web application reaches it through loopback. The original main site is a Laravel-based HTTP Monitoring Tool.

This is one Linux Docker target with one container. Apache/PHP, MariaDB, Gogs, OpenSSH and the root scheduler share the same target network namespace. Gogs remains bound to loopback and is not published as a player-facing port. Worker deployment and platform grading are out of scope.

## Confirmed normal Web application

Recovered from public source excerpts and observed requests. The original Laravel source repository was not publicly available, so the TryToPwn implementation is an evidence-based reconstruction, not a claim to possess the original source.

| Player-visible entry | Route / action | Expected normal behavior | Current verification |
|---|---|---|---|
| Homepage | GET `/` | Render HTTP Monitoring Tool and Webhook form | PASS in independent HTTP E2E (#47166979413) |
| Webhook form | POST `/webhook`, action `Test` | Validate submitted fields, fetch monitored URL and report health | PASS in independent HTTP E2E (#47166979413) |
| Webhook form | POST `/webhook`, action `Create` | Validate fields, persist a scheduled task and redirect to task detail | PASS in independent HTTP E2E (#47166979413) |
| Task detail | GET `/webhook/{uuid}` | Display saved task information and Delete action | PASS in independent HTTP E2E (#47166979413) |
| Task detail | POST `/webhook`, action `Delete` | Delete the selected task and return to homepage | PASS in independent HTTP E2E (#47166979413) |
| Internal Gogs | GET `/api/v1/users/search?q=...` | Real Gogs user search; only reachable from target loopback | PASS in target health and exploit E2E (#47166979413) |

The form fields are `webhookUrl`, `monitoredUrl`, `frequency` and `onlyError`. Normal business behavior was tested from an independent HTTP client: Test delivers a real callback, Create persists a task, detail displays the saved row, Delete removes it, and direct loopback URLs are rejected. `onlyError` suppresses healthy notifications without changing the health result shown to the user, and invalid cron expressions are rejected before task persistence.

The Gogs user-search API is a genuine internal application. For TryToPwn scoring, the existing `susanne` user's ordinary `description` field will hold the Web Flag. This is an explicitly documented training-data addition, not an original HTB Flag or a new endpoint; the SQL injection must retrieve it through the real Gogs user-search query.

## Confirmed exploit and privilege boundaries

1. Redirect-following SSRF through the normal Webhook test reaches loopback Gogs despite initial URL validation.
2. Gogs v0.5.5.1010 Beta has a source-confirmed SQL injection in the user-search query. Its real SQLite user records expose the PBKDF2 hash and salt through a UNION-controlled username field.
3. The recovered Gogs account credential is reused for the real Linux SSH user `susanne` (the Gogs and Linux usernames are both `susanne`).
4. The SSH user can read the Laravel `.env` MySQL credentials and update task records directly.
5. A root-run per-minute Artisan scheduler reads task rows and calls `HealthChecker::check`. The checker uses `file_get_contents` on `monitoredUrl`, then POSTs the result to `webhookUrl`.
6. Altering a stored task bypasses the Web controller's URL validation; the root scheduler can read a root-only local file and send its contents to the webhook. The recovered root SSH key provides the final root login.

Root is **not** an Artisan file-write or sudo exploit. It is database task manipulation followed by root-scheduled local file read and webhook exfiltration.

## Evidence and source pins

See [SOURCE-LOCK.md](SOURCE-LOCK.md) for:
- Gogs v0.5.5 tag commit and official binary release.
- Exact vulnerable API handler and SQL construction.
- Gogs password-hash derivation.
- Recovered Laravel routes, URL validation, task schema, scheduler and file-read behavior.
- Original OS/service fingerprints and known reconstruction boundaries.

## Current implementation decisions

- Pin the real Gogs v0.5.5.1010 Beta binary and SQLite database.
- Reconstruct the normal HTTP Monitoring Tool behavior with a real pinned Laravel 13.x framework release. The original Laravel patch version remains unverified and will not be guessed.
- Use a real MySQL-compatible database, real OpenSSH and a real root scheduler. Record all OS/database version deviations.
- Derive Challenge and Flag boundaries only after the normal application and all actual security boundaries are implemented. No arbitrary extra services, fake endpoints or predeclared Flag count.

## Current implementation

- Added a pinned Laravel 13.17+ reconstruction with real MySQL-backed tasks, the recovered routes, URL rule, webhook checker and root scheduler.
- Added a one-container Debian/PHP/Apache/MariaDB/OpenSSH runtime and the official Gogs v0.5.5 release download. Gogs is configured for loopback-only port 3000 and SQLite.
- The original application source was not public; the Laravel code is a reconstruction from recovered source excerpts. The original Laravel patch release remains unknown.
- The Gogs install is automated through its genuine first-run web installer. The Gogs and SSH account are both `susanne`.
- The Web Flag is seeded into the existing Gogs `user.description` field for `susanne`; User and Root Flags use `/home/susanne/user.txt` and `/root/root.txt`. The Web Flag is a training-only data addition, not an original HTB fact.
- Runtime: Debian 12, PHP 8.3 from packages.sury.org, Laravel 13.17+, Apache, MariaDB 10.11, OpenSSH, cron and Gogs `0.5.5.1010 Beta` with SQLite. MariaDB 10.11 is a documented compatible substitute for the original MySQL 5.7.
- Final image size: **647,125,447 bytes (617.1 MiB)**. CI runtime sample: **130.2 MiB RAM, 33 PIDs** under a 768 MiB / 256 PID test limit.
- CI verified the versioned three-Flag manifest and all Challenge answers, built and started one target, passed health checks, tested normal HTTP business flows, then retrieved Web, User and Root Flags through the actual player-facing chain. The test-only receiver and SSH password client run outside the target and are not part of the delivered image.

## Challenges and release

- [HTTP Monitoring](../../challenges/health-web/HTTP%20Monitoring.md): Web SSRF + SQLi, one Flag.
- [SSH Access](../../challenges/health-user/SSH%20Access.md): cumulative Web + SSH User objectives, two separate Quiz stages.
- [Root Access](../../challenges/health-root/Root%20Access.md): cumulative Web + User + Root objectives, three separate Quiz stages.
- All three Challenges share one target image and one immutable `0.1.0` Flag manifest. The same earlier Flag is reused in later Challenges; it is not regenerated.
- [Complete Lab writeup](writeup.md) is the master source; derived Challenge writeups are generated by `scripts/sync_challenge_writeups.py`.

## Desktop frontend acceptance

The consolidated frontend-review branch adds a real desktop Chromium run at **1440×1000**. It covers the original Laravel application's actual player-facing pages and form actions:

- Homepage title, hero, About and For Developers content, brand navigation and local CSS delivery.
- Webhook form fields, both notification modes, and the real Test callback with visible healthy feedback.
- Create a persisted MySQL task, follow its UUID detail route, verify saved values and delete it.
- Reject a direct loopback monitored URL with a visible validation message.
- Reject invalid cron syntax before task creation.
- Capture screenshots for the homepage, Test result, task details, delete result and both validation states.

The browser test runs in a temporary non-root Playwright container against the same isolated target instance as the normal-business and player-path tests. It does not use Docker exec, target filesystem access, database shortcuts or test-only application routes. It uses only a desktop viewport; mobile viewport/device testing is out of scope.

Latest verification: [Health application and desktop browser acceptance CI #47684062468](https://github.com/10010100111000/AttackBoxModule/actions/runs/47684062468) passed the desktop browser, independent business checks and complete player-side Web → Gogs SQLi → SSH User → root scheduler → SSH Root chain. The run retrieved all three Flags from the player-facing services and uploaded the `health-desktop-browser-evidence` screenshots.

## Acceptance evidence

- [Health application and target acceptance CI #47166979413](https://github.com/10010100111000/AttackBoxModule/actions/runs/47166521736) passed: manifest/answer consistency, image build, one-container startup, health check, normal business HTTP E2E, redirect SSRF, real Gogs SQLi, PBKDF2 dictionary recovery, SSH User, SSH-side DB task update, root scheduler file-read/webhook and SSH Root.
- CI does not use `docker exec`, target filesystem mounts, direct target DB reads, manifest/seed reads or test-only endpoints to obtain any Flag. The image's release-seed directory is root-only; the SSH E2E also verifies that susanne cannot read web/user/root seed files. All three values are compared only after player-side retrieval.
- Only the target image is a deliverable; the webhook receiver and `sshpass` are temporary CI-side tools.
