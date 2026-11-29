# Race — Grav CMS / TOCTOU Lab

**Status:** Initial runtime prototype only; not a complete or releasable Lab.  
**Reference:** https://0xdf.gitlab.io/2025/09/02/htb-race.html

## Current prototype

The first image layer uses:
- Official Grav Admin distribution 1.7.43 (bundled Grav core and Admin plugin dependencies).
- PHP 8.1 Apache runtime.
- phpSysInfo 3.3.4.
- OpenSSH server and cron under Supervisor.

The Grav Admin distribution is downloaded from the official 1.7.43 release asset. The phpSysInfo source is pinned to tag v3.3.4. These are initial prototype pins; phpSysInfo's exact version in the original HTB image is not confirmed.

## Not yet implemented

- Original Race site content, theme and Grav account YAMLs.
- Original Race phpSysInfo Basic Auth credential and process-list disclosure; current prototype uses admin:admin pending confirmation against reference.
- Real process-list disclosure and backup cron setup.
- Exact Admin/Form/Login/Email dependency versions from the original exported site.
- The backup account and working full-site export.
- The fresh password-reset token workflow.
- Verification of CVE-2024-28116 against the actual bundled Twig version and editor role.
- The SSH max account, original backup script and secure-cron-runner FIFO/TOCTOU path.
- CI-generated versioned User/Root Flags and independent attacker E2E.

The image must not be marked complete or published as a finished player target until those items are implemented and verified. The current entrypoint intentionally does not create fake users, credentials, vulnerable endpoints or a privilege-escalation shortcut.

## Build and inspect

    docker build -t ttp-race:prototype -f labs/race/Dockerfile labs/race
    docker run --rm --name race-prototype -p 8080:80 -p 2222:22 ttp-race:prototype

Measure the resulting image size, idle memory, PID count and startup/health time. These values are prototype measurements only and should be added here only after a real build is run.

## Intended final player path

1. phpSysInfo Basic Auth and process-list disclosure.
2. Grav Admin login as the restricted backup account.
3. Grav Admin backup export exposing the file-backed CMS account store.
4. Fresh password-reset token recovery for the editor account.
5. CVE-2024-28116 Twig sandbox bypass to a www-data foothold.
6. Backup-script comment reveals SSH credentials for max.
7. max obtains User Flag and abuses the real secure-cron-runner MD5 check/execute TOCTOU flaw using a FIFO to obtain Root Flag.

No external database, MinIO, Redis, ImageMagick or browser is required by the reference path.
