# Race — Grav CMS / TOCTOU Lab

**Status:** Base runtime prototype only; not a complete or releasable Lab.  
**Reference:** https://0xdf.gitlab.io/2025/09/02/htb-race.html

## Current prototype

- Official Grav Admin distribution 1.7.43.
- PHP 8.1 Apache runtime with curl, DOM, GD, mbstring, SimpleXML and ZIP extensions.
- phpSysInfo 3.3.4 with the real PS process-tree plugin enabled.
- Apache Basic Auth on `/sysinfo/`; the current smoke credential is `admin:admin`.
- OpenSSH and cron packages are present; they are not yet configured with reconstructed player accounts or attack-chain jobs.
- Site root redirects to `/racers/`.

## Important: not yet reconstructed

The previous prototype briefly contained placeholder backup credentials, a made-up local SFTP destination, a `max` account and a simplified secure-cron-runner. Those were removed from the Docker build because they had not been verified against the original machine artifacts. Do not treat them as part of the intended player path.

Still required:
- Original Race site pages, assets, theme and Grav account YAMLs.
- Exact Admin/Form/Login/Email plugin versions from the original exported site.
- phpSysInfo credential and real process-list command from the reference.
- Actual offsite backup service relationship and working Grav backup export.
- Password-reset request and fresh token recovery workflow.
- Verification of CVE-2024-28116 against the actual bundled Twig version and editor role.
- Original SSH credential pivot and account permissions.
- Exact root cron runner, script ownership/modes, hash verification and FIFO/TOCTOU behavior.
- CI-generated versioned User/Root Flags and independent attacker E2E.

No fake vulnerability endpoint, arbitrary SSH credential, local replacement backup service or simplified Root shortcut is accepted.

## Build and inspect

```sh
docker build -t ttp-race:prototype -f labs/race/Dockerfile labs/race
docker run --rm --name race-prototype -p 8080:80 -p 2222:22 ttp-race:prototype
```

The current healthcheck verifies the root redirect, Grav route, unauthenticated phpSysInfo 401 response, authenticated phpSysInfo response and SSH host-key generation. It does not prove the process-list credential disclosure or the full attack chain.

Record image size, idle memory, PID count and startup/health time only after a successful build. No current measurements are claimed.

## Intended original path

1. Discover phpSysInfo and its Basic Auth-protected process list.
2. Recover the backup-service credential and authenticate to the restricted Grav backup account.
3. Use the real Grav Admin backup export to inspect the flat-file account store.
4. Recover a fresh editor password-reset token from a subsequent backup.
5. Use CVE-2024-28116 Twig sandbox bypass to obtain a www-data foothold.
6. Recover the SSH user credential from the original backup script.
7. Obtain User Flag and reproduce the authentic secure-cron-runner MD5/FIFO/TOCTOU Root path.

No external database, MinIO, Redis, ImageMagick or browser is assumed necessary; verify against the original artifacts before finalizing.
