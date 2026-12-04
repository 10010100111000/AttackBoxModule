# Race — Grav CMS / TOCTOU Lab

**Status:** Race Web and integrated Linux attack chains both pass CI. Versioned Web/User/Root Flags 1.1.0 are synchronized and validated; GHCR image publication was intentionally skipped.  
**Reference:** https://0xdf.gitlab.io/2025/09/02/htb-race.html

## Reconstructed stack

- Ubuntu 22.04, Grav Admin distribution 1.7.43, PHP 8.1 and Apache.
- phpSysInfo 3.3.4 with the real Process Tree plugin, HTTP Basic Auth and a command-scoped sudo rule for `ps` so it can read root-owned process arguments without running Apache as root.
- Grav flat-file accounts: admin, backup and patrick.
- Native Grav Email/Login plugin configuration. A sender identity is set so the real Forgot Password controller generates and persists its reset token before attempting delivery. The image intentionally has no sendmail/SMTP transport, so outbound email is not delivered; the token is recovered from the native Grav backup.
- OpenSSH, cron and Supervisor.
- The original offsite backup script using Ubuntu 22.04's native curl 7.81.0/SFTP client, and the MD5 secure-cron-runner from the reference. CI verified that this curl build leaves the `-u` credential visible in the real process arguments.
- Dedicated Web Flag at `/var/lib/race/web.txt` (`root:www-data:0640`), plus Linux User/Root flags. The Web Flag is readable by the actual Twig RCE process (`www-data`) but not by `max`; seeds are copied from a separate build stage directly to their final protected paths.
- One image serves two Challenges: a focused Web Security objective ending at `www-data`, and the integrated Linux Privilege Escalation objective continuing through SSH `max` to Root.
- CI test scripts are copied into `/tmp/race-ci-tests` only in the disposable validation container. They are not part of the target image.

No external database, MinIO, Redis, ImageMagick or browser is required by the reference path. The final runtime image uses Ubuntu 22.04 with system PHP 8.1, Apache and curl; fetch/build-only packages are excluded.

**AttackBox Challenges:** [`Race Web`](../../challenges/race-web/Race%20Web.md) (Web Security) · [`Race`](../../challenges/race/Race.md) (Linux Privilege Escalation)  
**Web writeup:** [`Race Web 官方题解`](../../challenges/race-web/writeup.md)  
**Full-chain writeup:** [`Race 官方题解`](../../challenges/race/writeup.md)  
**Runtime image size:** 123,289,994 bytes (117.6 MiB, uncompressed Docker image size; CI harness excluded, Flag seeds copied directly to protected paths).

## Intended player path

1. Discover /phpsysinfo and authenticate with the documented default Basic Auth credential.
2. Read the cron-launched curl SFTP process arguments to recover the backup credential.
3. Reuse that credential to sign into Grav Admin as the restricted backup account.
4. Use Tools → Backup to export the flat-file account store.
5. Submit a real Forgot Password request for Patrick, run another native backup and recover the fresh seven-day token from user/accounts/patrick.yaml.
6. Reset Patrick's password and sign in with his page-editing permissions.
7. Use the Grav 1.7.43 Twig sandbox bypass (CVE-2024-28116) to obtain a www-data foothold.
8. Recover max's SSH password from the original backup script comments.
9. Read User Flag and use the FIFO/TOCTOU flaw in the root MD5 cron runner to obtain Root Flag.

## Automated validation

The PR CI validates the Ubuntu 22.04 runtime and has dedicated checks for:
- Grav landing route, admin login route and exact core version.
- phpSysInfo Basic Auth 401/200 behavior, enabled PS process-tree plugin, command-scoped `sudo ps` permission and live backup credential disclosure from the actual curl process.
- Backup account password hash and native account ACLs.
- Native Grav Admin login as backup.
- Two native Grav backup actions around a real Patrick Forgot Password request.
- Fresh Patrick seven-day reset token present in the second backup archive.
- Chromium-driven native reset form submission and Patrick login.
- Grav Admin Add → Add Page, content creation, save, edit and re-save through the real browser UI.
- Public page rendering and persistence after restarting the target container.
- CVE-2024-28116 payload executing as www-data and reading the exact Web Flag through that real execution context.
- SSH/cron service startup and exact filesystem ownership/modes.
- FIFO-blocked MD5 check followed by replacement-script execution as root.

Latest [Race versioned release CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501844699) passed all three Flag checks, built the Ubuntu 22.04 image, validated the dedicated Web Flag through real Twig RCE as www-data, and completed the integrated Grav backup/reset, SSH, FIFO/TOCTOU Root path. The CI harness exercises the backup and Forgot Password requests over HTTP, inspects the generated reset token, then uses Chromium to reset Patrick's password and create/edit a normal page through the real Grav Admin UI. It verifies the public page and repeats the public check after restarting the target container. The separate Twig RCE test still injects its exploit page directly into the disposable target filesystem because that test validates the intended execution context, not the normal CMS page-creation workflow. The [Lab image CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501857422) also passed. Final runtime image size is 123,289,994 bytes (117.6 MiB). GHCR publication was skipped; no production image has been published.

## Build and local smoke

    docker build -t ttp-race:local -f labs/race/Dockerfile labs/race
    docker run --rm --name race-local -p 8080:80 -p 2222:22 ttp-race:local

The versioned release workflow generates or reuses a static Web/User/Root Flag set, synchronizes the image seeds and both Challenge answers, runs the Web and full-chain E2E checks, and commits the validated release artifacts. Its `publish_image` input defaults to `false`, so the first validated run can prepare the final Flags without publishing to GHCR; publishing requires an explicit `true` selection. Run 46501844699 completed successfully: versioned Flags 1.1.0 were generated, the Web/User/Root manifest, image seeds and both Challenge files matched, and the image passed both focused Web and integrated Linux validation. The CI harness is injected only into disposable containers; Root Flag is not readable by www-data or max. `publish_image=false`, so the GHCR publish step was skipped.

## Version and CVE notes

- Grav core is pinned to 1.7.43 with its upstream composer metadata/lockfile recorded in source-lock.json. The actual bundled plugin versions were read from the built image during CI: Admin 1.10.43, Form 7.2.1, Login 3.7.6 and Email 4.0.4.
- The primary Race walkthrough documents CVE-2024-28116 as the intended Twig sandbox bypass.
- CVE-2024-27923 is a separate Grav Form plugin advisory; do not attribute it to Grav core without pinning and verifying the Form plugin.
- Race's final privilege escalation is a filesystem TOCTOU/FIFO issue, not Web business-state race-condition coverage.
