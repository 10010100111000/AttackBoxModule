# Race — Grav CMS / TOCTOU Lab

**Status:** Base runtime prototype only; not a complete or releasable Lab.  
**Reference:** https://0xdf.gitlab.io/2025/09/02/htb-race.html

## Current prototype

- Official Grav Admin distribution 1.7.43.
- PHP 8.1 Apache runtime with curl, DOM, GD, mbstring, SimpleXML and ZIP extensions.
- phpSysInfo 3.3.4 with the real PS process-tree plugin enabled.
- Apache Basic Auth on `/phpsysinfo/`; the current smoke credential is `admin:admin`.
- OpenSSH and cron packages are present; they are not yet configured with reconstructed player accounts or attack-chain jobs.
- Site root redirects to `/racers/`.

## Important: not yet reconstructed

The previous prototype briefly contained placeholder backup credentials, a made-up local SFTP destination, a `max` account and a simplified secure-cron-runner. Those were removed from the Docker build because they had not been verified against the original machine artifacts. Do not treat them as part of the intended player path.

Still required:
- Original Race site pages, assets and theme.
- Source-derived `admin`, `backup` and `patrick` account YAMLs are now seeded into Grav's native `user/accounts/` directory. Patrick's checked-in reset token is the expired reference token; the live token must be generated through the real Forgot Password controller.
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

## Source-backed reconstruction details recovered from the primary walkthrough

The 0xdf article contains the following concrete site/account behavior. These are reference observations; the original exported site archive itself is not included in this repository yet.

- The landing page returns HTTP 200 and uses JavaScript to redirect to `/racers/`.
- phpSysInfo is at `/phpsysinfo`, protected by HTTP Basic Auth. The documented working credential is `admin:admin`.
- The process tree reveals a cron-launched curl SFTP backup command. The command-line credential is for the restricted Grav account named `backup`; it does not authenticate over SSH.
- Grav Admin is at `/racers/admin`. The backup account has only `admin.login` and `admin.maintenance`, enough to use Tools > Backup.
- The backup exports the Grav file tree, including `user/accounts/admin.yaml`, `backup.yaml` and `patrick.yaml`.
- The backup identifies Grav core as 1.7.43.
- The Patrick account contains an expired reset value. Requesting a new password reset and downloading another backup exposes a fresh one-hour token in the updated YAML.
- Patrick has page-editing rights but is not a super administrator. This permission level is sufficient for the Twig sandbox issue below.
- The primary writeup uses CVE-2024-28116 for the intended Twig sandbox bypass to a www-data shell. It also demonstrates a separate malicious-theme/proxy route.
- The backup script comments contain the SSH password reused by the local account `max`.
- `max` belongs to group `racers`; `/usr/local/share/race-scripts` is group-writable and setgid. The root cron runner checks an MD5 and then executes a path in that directory. The FIFO/named-pipe technique stalls the hash operation while the path is swapped.
- The exact reference writeup and its code excerpts are at https://0xdf.gitlab.io/2025/09/02/htb-race.html.

### CVE correction — important

CVE-2024-27923 is **not a Grav core version advisory**: the official Grav security advisory identifies the affected package as the separate Grav Form plugin (versions <= 7.2.1, fixed in 7.2.2). Do not infer its status from the Grav core version alone. The 0xdf Race walkthrough documents CVE-2024-28116 as the intended SSTI/RCE route for Grav core 1.7.43. It also describes a separate malicious-theme/proxy path. Keep these distinct; do not add the Form-plugin CVE unless the exact Form plugin version and original Race site configuration are verified.

For Grav 1.7.43, the primary Race writeup uses **CVE-2024-28116** (Twig sandbox bypass, fixed in 1.7.45). The source walkthrough explicitly says this was the intended route; the malicious-theme route is an alternative. Keep the two findings distinct.

Sources:
- Race full walkthrough: https://0xdf.gitlab.io/2025/09/02/htb-race.html
- CVE-2024-27923 Form plugin advisory (separate package): https://github.com/getgrav/grav/security/advisories/GHSA-f6g2-h7qv-3m5v

### Reconstruction policy

Do not copy the original account hashes/reset tokens into a static seed and assume they remain valid. The original Patrick reset token is expired. Build the account YAMLs from a clearly documented source-derived template, then initialize a fresh token through Grav's real password-reset controller during the lab's controlled setup. Preserve the observable behavior (failed email delivery is acceptable if the token is still persisted) and verify the token can be recovered from the next genuine Grav backup. The actual CMS account and backup data should be seeded into Grav's native file-backed structure, not exposed through a substitute API.
