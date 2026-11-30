# Race — Grav CMS / TOCTOU Lab

**Status:** Full-chain prototype under CI validation; not yet releasable.  
**Reference:** https://0xdf.gitlab.io/2025/09/02/htb-race.html

## Reconstructed stack

- Grav Admin distribution 1.7.43, PHP 8.1 and Apache.
- phpSysInfo 3.3.4 with the real Process Tree plugin and HTTP Basic Auth.
- Grav flat-file accounts: admin, backup and patrick.
- Native Grav Email/Login plugin configuration. The sender address is intentionally unset so the native Forgot Password controller persists the fresh token and then reports the email configuration error.
- OpenSSH, cron and Supervisor.
- The original offsite backup script and MD5 secure-cron-runner from the reference.
- Linux user max, racers group, group-writable setgid script directory, User/Root flag paths.

No external database, MinIO, Redis, ImageMagick or browser is required by the reference path.

## Intended player path

1. Discover /phpsysinfo and authenticate with the documented default Basic Auth credential.
2. Read the cron-launched curl SFTP process arguments to recover the backup credential.
3. Reuse that credential to sign into Grav Admin as the restricted backup account.
4. Use Tools → Backup to export the flat-file account store.
5. Submit a real Forgot Password request for Patrick, run another native backup and recover the fresh one-hour token from user/accounts/patrick.yaml.
6. Reset Patrick's password and sign in with his page-editing permissions.
7. Use the Grav 1.7.43 Twig sandbox bypass (CVE-2024-28116) to obtain a www-data foothold.
8. Recover max's SSH password from the original backup script comments.
9. Read User Flag and use the FIFO/TOCTOU flaw in the root MD5 cron runner to obtain Root Flag.

## Automated validation

The PR CI now has dedicated checks for:
- Grav landing route, admin login route and exact core version.
- phpSysInfo Basic Auth 401/200 behavior and enabled PS process-tree plugin.
- Backup account password hash and native account ACLs.
- Native Grav Admin login as backup.
- Two native Grav backup actions around a real Patrick Forgot Password request.
- Fresh Patrick reset token present in the second backup archive.
- CVE-2024-28116 payload executing as www-data.
- SSH/cron service startup and exact filesystem ownership/modes.
- FIFO-blocked MD5 check followed by replacement-script execution as root.

These tests are not considered passed until the latest PR workflow finishes successfully. A green image-build job alone is not sufficient.

## Build and local smoke

    docker build -t ttp-race:prototype -f labs/race/Dockerfile labs/race
    docker run --rm --name race-prototype -p 8080:80 -p 2222:22 ttp-race:prototype

CI-generated release Flags still need a versioned release manifest and Challenge-answer synchronization before a publishable image is created. No production image is being published from this Draft PR.

## Version and CVE notes

- Grav core is pinned to 1.7.43 with its upstream composer metadata/lockfile recorded in source-lock.json.
- The primary Race walkthrough documents CVE-2024-28116 as the intended Twig sandbox bypass.
- CVE-2024-27923 is a separate Grav Form plugin advisory; do not attribute it to Grav core without pinning and verifying the Form plugin.
- Race's final privilege escalation is a filesystem TOCTOU/FIFO issue, not Web business-state race-condition coverage.
