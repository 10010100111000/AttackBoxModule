# Race — Grav CMS / TOCTOU Lab

**Status:** Runtime and first host-service prototype; not a complete or releasable Lab.
**Reference:** https://0xdf.gitlab.io/2025/09/02/htb-race.html

## Current prototype

- Official Grav Admin distribution 1.7.43 (bundled core/Admin release).
- PHP 8.1 Apache runtime with curl, DOM, GD, mbstring, SimpleXML and ZIP extensions.
- phpSysInfo 3.3.4 with the real PS process-tree plugin enabled.
- Apache Basic Auth on `/sysinfo/` using the reference training credential `admin:admin`.
- Root cron invokes a secure-cron-runner wrapper every minute.
- A backup script uses curl's real SFTP protocol and resolves the backup hostname to the target's own SSH/SFTP service with `--resolve`; the process list exposes the active backup credentials while cron runs. This is a deliberate self-contained reconstruction of the backup endpoint, not a claim that the original external host runs inside the target.
- Linux user `max` and the `racers` group are present; the group-writable script directory is prepared for the later TOCTOU stage.
- The site root redirects to `/racers/`.

## Not yet implemented / not yet validated

- Original Race site pages, assets, theme, Grav account YAMLs and password policy content.
- Exact original Grav Admin/Form/Login/Email plugin versions from the original exported site.
- Real Grav backup account and a working full-site export.
- Password-reset request and fresh token recovery workflow.
- Verification of CVE-2024-28116 against the actual bundled Twig version and editor role.
- SSH password pivot for `max` and the exact user Flag.
- Root runner MD5/FIFO race has been scaffolded but must be checked against the original file ownership, modes, hash and cron timing. It is not yet accepted.
- CI-generated versioned User/Root Flags and independent attacker E2E.

The current `admin:admin`, backup service credential and `max` SSH credential are reconstruction values from the public Race reference. The prototype is not a finished player target. Do not mark it complete or publish it until every path is verified. No fake vulnerability endpoint or shortcut has been added.

## Build and inspect

    docker build -t ttp-race:prototype -f labs/race/Dockerfile labs/race
    docker run --rm --name race-prototype -p 8080:80 -p 2222:22 ttp-race:prototype

The healthcheck verifies the root redirect, Grav route, unauthenticated phpSysInfo 401 response, authenticated phpSysInfo response, SSH host key and `max` account. It does not yet prove the intended process-list credential disclosure or the full attack chain.

Measure final image size, idle memory, PID count and startup/health time after a successful build. No measurements are claimed yet.

## Intended final player path

1. Discover the root redirect and Grav installation.
2. Use phpSysInfo Basic Auth and the process list to discover the backup service credential.
3. Log into Grav Admin as the restricted backup account.
4. Export the real Grav backup and inspect the flat-file account store.
5. Request a fresh password-reset token for the editor account and recover it from a subsequent backup.
6. Use CVE-2024-28116 Twig sandbox bypass to obtain a www-data foothold.
7. Recover SSH credentials for `max` from the backup script comments.
8. Obtain User Flag and abuse the authentic secure-cron-runner MD5 check/execute FIFO/TOCTOU flaw to obtain Root Flag.

No external database, MinIO, Redis, ImageMagick or browser is required by the reference path.