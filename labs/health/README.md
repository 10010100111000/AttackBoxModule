# HTB Health — single-target reconstruction

**Status:** source research has established the original attack path and the vulnerable Gogs source. Application implementation and runtime verification have not yet passed. No Challenge is open and no Flag is marked validated.

## Original machine and implementation scope

Health is an HTB Linux / Medium machine. The original exposes HTTP on TCP 80 and SSH on TCP 22. Gogs 0.5.5.1010 Beta listens on TCP 3000 but is filtered from the player's network; the Web application reaches it through loopback. The original main site is a Laravel-based HTTP Monitoring Tool.

This is one Linux Docker target with one container. Apache/PHP, MySQL, Gogs, OpenSSH and the root scheduler will share the same target network namespace. Gogs remains bound to loopback and is not published as a player-facing port. Worker deployment and platform grading are out of scope.

## Confirmed normal Web application

Recovered from public source excerpts and observed requests. The original Laravel source repository was not publicly available, so the TryToPwn implementation is an evidence-based reconstruction, not a claim to possess the original source.

| Player-visible entry | Route / action | Expected normal behavior | Current verification |
|---|---|---|---|
| Homepage | GET `/` | Render HTTP Monitoring Tool and Webhook form | Not implemented |
| Webhook form | POST `/webhook`, action `Test` | Validate submitted fields, fetch monitored URL and report health | Not implemented |
| Webhook form | POST `/webhook`, action `Create` | Validate fields, persist a scheduled task and redirect to task detail | Not implemented |
| Task detail | GET `/webhook/{uuid}` | Display saved task information and Delete action | Not implemented |
| Task detail | POST `/webhook`, action `Delete` | Delete the selected task and return to homepage | Not implemented |
| Internal Gogs | GET `/api/v1/users/search?q=...` | Real Gogs user search; only reachable from target loopback | Not implemented |

The form fields are `webhookUrl`, `monitoredUrl`, `frequency` and `onlyError`. Normal business behavior must be tested before the exploit chain is accepted.

## Confirmed exploit and privilege boundaries

1. Redirect-following SSRF through the normal Webhook test reaches loopback Gogs despite initial URL validation.
2. Gogs v0.5.5.1010 Beta has a source-confirmed SQL injection in the user-search query. Its real SQLite user records expose the PBKDF2 hash and salt through the JSON response.
3. The recovered credential authenticates to the real SSH user account.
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
- Reconstruct the normal HTTP Monitoring Tool behavior with a real pinned Laravel framework release. The original Laravel patch version remains unverified and will not be guessed.
- Use a real MySQL-compatible database, real OpenSSH and a real root scheduler. Record all OS/database version deviations.
- Derive Challenge and Flag boundaries only after the normal application and all actual security boundaries are implemented. No arbitrary extra services, fake endpoints or predeclared Flag count.

## Acceptance gates

- Build and start one target image; verify health, HTTP/SSH ports, loopback-only Gogs, image size and runtime resources.
- Verify normal homepage, Test, Create, task detail, Delete, persistence, validation and scheduler behavior with an independent client.
- Use a temporary unprivileged attacker to exercise the real redirect SSRF and Gogs SQLi; verify the real Gogs hash algorithm and SSH credential pivot.
- Verify the database task update from the SSH user and the root scheduler's actual file-read/webhook path. Each open Flag stage must be retrieved through its player-facing boundary.
- No `docker exec`, target filesystem mounts, direct target DB reads, CI seed/manifest reads or test-only backdoors may substitute for exploit E2E.
- Generate versioned Flags and synchronize all Challenge answers only after the Flag stages are designed. Complete the Lab writeup master and derive Challenge writeups.
- Do not merge until engineering CI, normal business checks and every open-stage real exploit E2E pass.
