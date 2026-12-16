# Race — Grav CMS / TOCTOU Lab

**Status:** The current audit-branch image workflow Run #2486 completed successfully for the rebuilt target, including native Grav backup/reset, Patrick's real Admin page editor, the actual Twig sandbox-bypass payload submitted through CodeMirror, `www-data` execution, exact Web Flag retrieval, persistence after restart, and Admin page deletion/cache invalidation. The Twig payload is no longer written directly into the target filesystem; `rce.sh` only verifies the public page.

**Current audit-branch player-chain acceptance passed:** Race Lab Run #2525 (`49711546227`) completed the real player path from public HTTP. Patrick created the Twig-enabled page through the native Grav Admin editor; the rendered Twig RCE returned the exact Web Flag and the readable backup-script `OFFSITE_PASS` comment. The independent `player-toctou.py` runner then authenticated over a separate SSH connection as `max`, retrieved the exact User Flag, created the FIFO, waited for the root `md5sum` check, replaced the path while the original file bytes satisfied the expected digest, and used the resulting SUID Bash to retrieve the exact Root Flag with UID 0. The workflow also verified native backup download/reset, Admin page creation/edit/delete, cache invalidation, persistence across restart and the Web Flag after restart. The old `toctou.sh` remains only a component-level test using `runuser`; it is not used as player-chain evidence. A follow-up Run #2526 adds stricter verification that the `md5sum` process is actually holding the FIFO descriptor before the replacement; that regression rerun is in progress.

The audit-branch Run #2486 is evidence for the Web and component behaviors only; it is not evidence that the complete Web → SSH → TOCTOU Root player chain passes. The lab-image workflow's publish guard has also been corrected so future audit-branch pushes cannot publish images; only `main` pushes or explicit `workflow_dispatch` releases may publish.
**Reference:** https://0xdf.gitlab.io/2025/09/02/htb-race.html

## Reconstructed stack

- Ubuntu 22.04, Grav Admin distribution 1.7.43, PHP 8.1 and Apache.
- phpSysInfo 3.3.4 with the real Process Tree plugin, HTTP Basic Auth and a command-scoped sudo rule for `ps` so it can read root-owned process arguments without running Apache as root.
- Grav flat-file accounts: admin, backup and patrick.
- Native Grav Email 4.0.4 and Login 3.7.6 plugins. The real Forgot Password controller sends through Grav's SMTP transport to a pinned Mailpit v1.34.1 service bound to loopback (`127.0.0.1:1025`). Mailpit's SMTP listener and inbox/API (`127.0.0.1:8025`) are not exposed to the challenge network; messages are captured locally and are not relayed to external recipients. CI verifies that a real reset email is captured while the intended token recovery remains through the native Grav backup.
- OpenSSH, cron and Supervisor.
- The original offsite backup script using Ubuntu 22.04's native curl 7.81.0/SFTP client, and the MD5 secure-cron-runner from the reference. CI verified that this curl build leaves the `-u` credential visible in the real process arguments.
- Dedicated Web Flag at `/var/lib/race/web.txt` (`root:www-data:0640`), plus Linux User/Root flags. The Web Flag is readable by the actual Twig RCE process (`www-data`) but not by `max`; seeds are copied from a separate build stage directly to their final protected paths.
- One image serves two Challenges: a focused Web Security objective ending at `www-data`, and the integrated Linux Privilege Escalation objective continuing through SSH `max` to Root.
- CI test scripts are copied into `/tmp/race-ci-tests` only in the disposable validation container. They are not part of the target image.

No external database, MinIO, Redis, ImageMagick or browser is required by the reference path. The final runtime image uses Ubuntu 22.04 with system PHP 8.1, Apache and curl; fetch/build-only packages are excluded.

**AttackBox Challenges:** [`Race Web`](../../challenges/race-web/Race%20Web.md) (Web Security) · [`Race`](../../challenges/race/Race.md) (Linux Privilege Escalation)  
**Web writeup:** [`Race Web 官方题解`](../../challenges/race-web/writeup.md)  
**Full-chain writeup:** [`Race 官方题解`](../../challenges/race/writeup.md)  
**Runtime image size:** 137,037,981 bytes (130.7 MiB, uncompressed Docker image size after adding the pinned Mailpit SMTP capture service; CI harness excluded, Flag seeds copied directly to protected paths).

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
- Real Grav password-reset email captured by the loopback-only Mailpit SMTP service.
- Chromium-driven native reset form submission and Patrick login.
- Grav Admin Add → Add Page, content creation, save, edit and re-save through the real browser UI.
- Grav Admin page deletion through the real browser UI, Pages-list removal and public HTTP 404.
- Public page rendering and persistence after restarting the target container.
- CVE-2024-28116 payload executing as www-data and reading the exact Web Flag through that real execution context.
- SSH/cron service startup and exact filesystem ownership/modes.
- FIFO-blocked MD5 check followed by replacement-script execution as root.

Previous [Race versioned release CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501844699) passed the Web/User/Root validation and full Grav backup/reset, SSH and FIFO/TOCTOU path. The current PR extends the disposable CI harness with Chromium: it submits the native reset form, logs in as Patrick, creates and edits a page through Grav Admin, verifies the public route, restarts the target, and verifies that the edited page remains available. The backup-token test now downloads the archive through the authenticated Grav Admin backup-history link and extracts the fresh reset token from that downloaded ZIP. Chromium also creates a harmless Twig-enabled page through Patrick's real Admin editor, verifies its public rendering, and confirms it survives restart. The remaining shortcut is the actual Twig sandbox-bypass payload: `rce.sh` still places that payload directly in the disposable target filesystem instead of submitting it through the Admin editor. This proves the exploit execution context and Web Flag permissions, but not the complete player-visible page-creation-to-RCE sequence. The audit-branch functional acceptance is pending; no Worker deployment is involved.

## Local email capture

Mailpit v1.34.1 is included as a SHA-256-pinned static binary. Grav Email uses its native SMTP transport to submit password-reset messages to `127.0.0.1:1025`. Mailpit's SMTP listener and HTTP inbox/API bind only to loopback (`127.0.0.1:1025` and `127.0.0.1:8025`); no additional container ports or public inbox route are exposed. This gives the actual Login plugin a working SMTP transport for business acceptance while preserving the intended backup-based token recovery path. The captured inbox is stored in `/var/lib/mailpit/mailpit.db` and CI checks that the message remains available after a target container restart. Messages are not delivered to external recipients; configure a real SMTP provider separately if external mail delivery is required.

## Build and local smoke

    docker build -t ttp-race:local -f labs/race/Dockerfile labs/race
    docker run --rm --name race-local -p 8080:80 -p 2222:22 ttp-race:local

The versioned release workflow generates or reuses a static Web/User/Root Flag set, synchronizes the image seeds and both Challenge answers, runs the Web and full-chain E2E checks, and commits the validated release artifacts. Its `publish_image` input defaults to `false`, so the first validated run can prepare the final Flags without publishing to GHCR; publishing requires an explicit `true` selection. Run 46501844699 completed successfully: versioned Flags 1.1.0 were generated, the Web/User/Root manifest, image seeds and both Challenge files matched, and the image passed both focused Web and integrated Linux validation. The CI harness is injected only into disposable containers; Root Flag is not readable by www-data or max. `publish_image=false`, so the GHCR publish step was skipped.

## Version and CVE notes

- Grav core is pinned to 1.7.43 with its upstream composer metadata/lockfile recorded in source-lock.json. The actual bundled plugin versions were read from the built image during CI: Admin 1.10.43, Form 7.2.1, Login 3.7.6 and Email 4.0.4.
- The primary Race walkthrough documents CVE-2024-28116 as the intended Twig sandbox bypass.
- CVE-2024-27923 is a separate Grav Form plugin advisory; do not attribute it to Grav core without pinning and verifying the Form plugin.
- Race's final privilege escalation is a filesystem TOCTOU/FIFO issue, not Web business-state race-condition coverage.
