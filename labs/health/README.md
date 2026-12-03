# HTB Health — single-target reconstruction

**Status:** source research has established the original attack path and the vulnerable Gogs source. The Laravel application/runtime implementation is committed. A first image build succeeded, but target startup failed during Gogs initialization; the Gogs working-directory and data-directory permissions have since been corrected. The next CI run must verify startup and normal-business flows. Draft Challenge files and a versioned three-Flag manifest are present; no Flag stage is validated yet.

## Original machine and implementation scope

Health is an HTB Linux / Medium machine. The original exposes HTTP on TCP 80 and SSH on TCP 22. Gogs 0.5.5.1010 Beta listens on TCP 3000 but is filtered from the player's network; the Web application reaches it through loopback. The original main site is a Laravel-based HTTP Monitoring Tool.

This is one Linux Docker target with one container. Apache/PHP, MySQL, Gogs, OpenSSH and the root scheduler will share the same target network namespace. Gogs remains bound to loopback and is not published as a player-facing port. Worker deployment and platform grading are out of scope.

## Confirmed normal Web application

Recovered from public source excerpts and observed requests. The original Laravel source repository was not publicly available, so the TryToPwn implementation is an evidence-based reconstruction, not a claim to possess the original source.

| Player-visible entry | Route / action | Expected normal behavior | Current verification |
|---|---|---|---|
| Homepage | GET `/` | Render HTTP Monitoring Tool and Webhook form | Implemented; runtime not yet tested |
| Webhook form | POST `/webhook`, action `Test` | Validate submitted fields, fetch monitored URL and report health | Implemented; runtime not yet tested |
| Webhook form | POST `/webhook`, action `Create` | Validate fields, persist a scheduled task and redirect to task detail | Implemented; runtime not yet tested |
| Task detail | GET `/webhook/{uuid}` | Display saved task information and Delete action | Implemented; runtime not yet tested |
| Task detail | POST `/webhook`, action `Delete` | Delete the selected task and return to homepage | Implemented; runtime not yet tested |
| Internal Gogs | GET `/api/v1/users/search?q=...` | Real Gogs user search; only reachable from target loopback | Configured; runtime not yet tested |

The form fields are `webhookUrl`, `monitoredUrl`, `frequency` and `onlyError`. Normal business behavior must be tested before the exploit chain is accepted.

The Gogs user-search API is a genuine internal application. For TryToPwn scoring, the existing `susanne` user's ordinary `description` field will hold the Web Flag. This is an explicitly documented training-data addition, not an original HTB Flag or a new endpoint; the SQL injection must retrieve it through the real Gogs user-search query.

## Confirmed exploit and privilege boundaries

1. Redirect-following SSRF through the normal Webhook test reaches loopback Gogs despite initial URL validation.
2. Gogs v0.5.5.1010 Beta has a source-confirmed SQL injection in the user-search query. Its real SQLite user records expose the PBKDF2 hash and salt through a UNION-controlled username field.
3. The recovered Gogs account credential is reused for the separate real SSH user account `susanne` (Gogs account `susanne`; Linux account `susanne`).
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
- The Gogs install is automated through its genuine first-run web installer. The Gogs account is `susanne`; the separate SSH account is `susanne`.
- The Web Flag is seeded into the existing Gogs `user.description` field for `susanne`; User and Root Flags use the actual Linux account files. This is a training-only data addition, not an original HTB fact.
- The Docker image build and Gogs first-run installer passed with Gogs `0.5.5.1010 Beta`; MariaDB initialized and all Laravel migrations passed. The ordinary-business smoke found a test-client redirect-host issue, which is being corrected. The first container health run failed because Gogs started from the wrong working directory; this is being corrected.
- The first runtime image measured 973,628,888 bytes (~928 MiB), which is too large. The runtime base is being changed from the PHP upstream image to Ubuntu 24.04 packages to reduce the image before acceptance.
- No normal-business E2E or exploit E2E has passed yet.

## Acceptance gates

- Build and start one target image; verify health, HTTP/SSH ports, loopback-only Gogs, image size and runtime resources.
- Verify normal homepage, Test, Create, task detail, Delete, persistence, validation and scheduler behavior with an independent client.
- Use a temporary unprivileged attacker to exercise the real redirect SSRF and Gogs SQLi; verify the real Gogs hash algorithm and SSH credential pivot.
- Verify the database task update from the SSH user and the root scheduler's actual file-read/webhook path. Each open Flag stage must be retrieved through its player-facing boundary.
- No `docker exec`, target filesystem mounts, direct target DB reads, CI seed/manifest reads or test-only backdoors may substitute for exploit E2E.
- Generate versioned Flags and synchronize all Challenge answers only after the Flag stages are designed. Complete the Lab writeup master and derive Challenge writeups.
- Do not merge until engineering CI, normal business checks and every open-stage real exploit E2E pass.
