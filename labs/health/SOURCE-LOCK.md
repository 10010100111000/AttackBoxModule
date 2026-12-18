# Health source lock and evidence record

Research snapshot: 2026-12-04. This file separates observed original-machine facts from the implementation choices for the TryToPwn reconstruction.

## Original machine facts supported by public evidence

| Item | Observed original | Evidence / confidence |
|---|---|---|
| OS | Ubuntu 18.04.6 LTS | Independent SSH banner in Eric Hogue writeup |
| Public services | TCP 22 OpenSSH 7.6p1 Ubuntu 4ubuntu0.7; TCP 80 Apache 2.4.29 | Independent Nmap output |
| Internal service | Gogs on TCP 3000, filtered from the player network and reachable from the web application | Independent Nmap + redirect SSRF response |
| Gogs version | 0.5.5.1010 Beta | Original response footer and matching official release binary |
| Gogs database | SQLite3; `data/gogs.db`; `user` table has 27 columns | Gogs runtime output and database inspection in independent writeups |
| Web application | Laravel HTTP Monitoring Tool, title `HTTP Monitoring Tool`, host branding `health.htb` | Original page and framework fingerprints |
| Main Web routes | GET `/`; POST `/webhook`; GET `/webhook/{uuid}`; Laravel also exposes `api/user` and `sanctum/csrf-cookie` | Recovered `routes/web.php` and route-list output |
| Webhook fields | `webhookUrl`, `monitoredUrl`, `frequency`, `onlyError`; actions `Test`, `Create`, `Delete` | Recovered TaskController and observed form |
| Main database | MySQL database `laravel`; `tasks` contains UUID, webhookUrl, onlyError, monitoredUrl, frequency, timestamps | Recovered `.env`, schema and live-row observations |
| Root scheduler | Root runs `php artisan schedule:run` each minute | pspy observation |
| Root task behavior | Scheduler loads database tasks and calls HealthChecker; HealthChecker reads `monitoredUrl` with PHP `file_get_contents`, then POSTs result JSON to `webhookUrl` | Recovered scheduler and HealthChecker source |
| Privilege boundary | The SSH user can read the Laravel `.env` and modify the MySQL task records; root cron processes those records | Independent writeups |

The original Laravel application source is not available as a public upstream repository. Reconstruct its normal pages and behavior from the recovered source excerpts and public observations; do not claim the rebuilt Laravel code is the original source.

## Gogs: exact vulnerable upstream component

- Project: https://github.com/gogs/gogs
- Upstream tag: `v0.5.5`
- Tag commit: `54930c001df8316d8dfda450b5c39379df2cc1b1`
- Official release archive: https://github.com/gogs/gogs/releases/download/v0.5.5/linux_amd64.zip
- Archive size reported by GitHub Releases API: 7,831,817 bytes. Docker build now enforces that exact byte size and verifies the extracted executable's ELF machine field is x86-64 (`3e00`), then checks the runtime version string. GitHub Releases API does not publish an asset digest for this file; SHA-256 has not been independently measured, so no checksum is claimed or fabricated. The release asset remains pinned by its immutable upstream tag and URL, with size/architecture/version assertions as integrity guards.
- Runtime version reported by the binary: `0.5.5.1010 Beta`
- License: the v0.5.5 `LICENSE` file contains a BSD-style 3-clause license text; its exact text is copied to `LICENSE-GOGS.txt` in the target source tree.

Relevant source:
- `routers/api/v1/users.go`: https://github.com/gogs/gogs/blob/v0.5.5/routers/api/v1/users.go
- `models/user.go`: https://github.com/gogs/gogs/blob/v0.5.5/models/user.go
- `modules/base/tool.go`: https://github.com/gogs/gogs/blob/v0.5.5/modules/base/tool.go

The vulnerable API handler returns the user name and avatar fields. The model query trims and lowercases the keyword, then constructs the SQL condition by string concatenation:

```go
opt.Keyword = strings.TrimSpace(opt.Keyword)
opt.Keyword = strings.Split(opt.Keyword, " ")[0]
opt.Keyword = strings.ToLower(opt.Keyword)
err = x.Limit(opt.Limit).Where("type=0").And("lower_name like '%" + opt.Keyword + "%'").Find(&us)
```

The API response serializes `us[i].Name` as `username` and `us[i].AvatarLink()` as `avatar`. A UNION query can place the existing `description` column into the third result column (`name`), which the API then returns as `username`; this is how the training Web Flag is retrieved without a custom endpoint. This is a real vulnerable SQL query in the pinned Gogs source, not a simulated endpoint. The source's password derivation is PBKDF2-HMAC-SHA256, 10,000 iterations, 50-byte output, with the per-user salt.

The release archive is preferred over compiling this 2014 codebase with a modern Go toolchain. Before pinning it in the Dockerfile, verify the downloaded archive digest, executable architecture, shared-library requirements and runtime version in CI.

## Laravel application: reconstruction boundary

Publicly recovered source fragments establish:
- `routes/web.php` renders the homepage, displays a task by UUID and routes POST `/webhook` to `TaskController::create`.
- `TaskController` validates both submitted URLs with `SafeUrlRule`, tests the monitor immediately for the `Test` action, stores a `Task` for `Create`, and deletes a task for `Delete`.
- `SafeUrlRule` resolves the submitted hostname and rejects selected loopback/private ranges.
- `HealthChecker::check` calls `file_get_contents($monitoredUrl, false)`. PHP follows HTTP redirects by default, so validating only the initial URL does not prevent a redirect to the loopback-only Gogs service.
- The `tasks` table has fields `id`, `webhookUrl`, `onlyError`, `monitoredUrl`, `frequency`, `created_at`, `updated_at`.

The exact original Laravel framework patch release has not been established by the public material reviewed so far. The reconstruction uses Laravel 13.17+ on PHP 8.3, with the Laravel skeleton pinned to commit `f32d7019cbd0ab0c378b3154c551d0c60c553ebc`. This is a supported reconstruction choice, not an original-machine fact. Composer's security-advisory blocking remains enabled; no old advisory is ignored.

The current runtime uses Debian 12, PHP 8.3 from packages.sury.org, Apache, MariaDB 10.11, OpenSSH and the original Gogs binary. MariaDB 10.11 is a documented substitute for the original MySQL 5.7 service; the task schema and SQL protocol remain compatible. The root cron entry invokes `/usr/bin/php artisan schedule:run` every minute. The vulnerable behavior is application logic, not a Laravel CVE.

## Confirmed attack chain

1. A normal Webhook test makes the application fetch the monitored URL and POST the response body to the configured webhook.
2. The submitted URL passes the initial host validation, then responds with an HTTP redirect to loopback TCP 3000. The HTTP client follows the redirect and exposes the internal Gogs page/API response through the webhook.
3. The Gogs user-search API's real SQL injection exposes user-table fields. Gogs's password hash and salt can be recovered and checked against the original PBKDF2 implementation.
4. The cracked credential is reused for the separate OpenSSH user account `susanne`.
5. The SSH user can read the Laravel `.env` database credentials.
6. Root's scheduled Artisan task loads rows from MySQL and invokes the same HealthChecker. The SSH user can alter a task row directly in MySQL, bypassing the Web controller's URL validation.
7. The root-run HealthChecker reads the task's `monitoredUrl` as a local file path and POSTs the resulting body to the task's webhook URL. This can disclose root-readable material, including the root SSH private key, which is then used with the real SSH service to obtain root.

**Important correction:** Root is not obtained by replacing a writable Artisan file, exploiting an Artisan CVE, or using a sudo rule. The source-supported mechanism is MySQL task-record manipulation followed by a root-run scheduled file read and webhook exfiltration.

## TryToPwn implementation constraints

- Training-only Flag placement: seed the Web Flag into the existing `susanne` row's `description` field. It must be recovered by exploiting the real `/api/v1/users/search` SQL query and returned `username` field; do not add a custom API route.

- One Linux Docker target and one container only. Apache/PHP, MariaDB, Gogs, OpenSSH and the root scheduler share that target's network namespace.
- Expose the original public services (HTTP 80 and SSH 22). Keep Gogs bound to loopback on 3000; do not publish that port to the player.
- Use a real Gogs v0.5.5.1010 Beta binary with SQLite, not a replacement API or modern Gogs version.
- Rebuild the ordinary HTTP Monitoring Tool business from the recovered routes and UI: normal homepage, Test, Create, task detail, Delete, URL validation, persisted task records, frequency and only-error behavior.
- Keep the two distinct URL paths honest: the Web controller validates submitted URLs; the root scheduler later trusts the already-persisted database row.
- Use a real MySQL-compatible server and real OpenSSH. The current runtime uses MariaDB 10.11 in place of the original MySQL 5.7; the current PHP/Laravel and OS versions are documented in README.
- Three independently retrieved stages are now implemented: Web (Gogs profile description), User (/home/susanne/user.txt), and Root (/root/root.txt). The Web Flag is a training-only value placed in an existing Gogs profile field; the User and Root Flags use the actual OS permission boundaries.
