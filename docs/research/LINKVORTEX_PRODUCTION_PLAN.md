# LinkVortex production plan

Status: merged into main via PR #379 and published to GHCR. Main E2E #51039698599 and curriculum #51039698762 pass. CI run 51033843269 passes the pinned Ghost 5.58.0 / @tryghost/zip 1.1.34 build, first-boot Ghost/MySQL initialization, both HTTP vhosts and exposed Git metadata, authenticated CVE-2023-40028 ZIP-symlink arbitrary file read of the live production config, SMTP credential recovery, Bob SSH/User Flag, original Bob filesystem permissions, sudo allow-list and Ubuntu protected_symlinks=1, intended double-symlink disclosure of the root SSH private key, Root SSH/Root Flag, desktop Chromium public/Admin smoke, restart persistence and exact Manifest checks. The Web-to-User and cumulative Root Challenge files are authored. PR #379 merged as f7930768cdf9024a236d25cad83edc63c6354b4c. GHCR tags: `linkvortex-v1.0.0` and immutable `linkvortex-sha-f7930768cdf9`; digest `sha256:75b6ba6aee049391eb54237aa2351f1e8a70eba5175e5dfd3781499d9b7e5223`.

## Verified reference scope

- Ghost CMS 5.58.0 blog and administrator workflow.
- Separate development landing page with exposed Git metadata.
- Real Ghost CVE-2023-40028 authenticated content-import symlink arbitrary file read.
- Credential transition from the Ghost config to local SSH user `bob`.
- Sudo-authorized `/opt/ghost/clean_symlink.sh` and its real symlink-resolution flaw.

## Work gates

1. Lock upstream Ghost tag/image digest, Ghost database requirements, Apache and OpenSSH versions, and licenses.
2. Reconstruct the Ghost public blog and normal staff login/content workflows; preserve the dev landing page and Git repository as genuine files served by the web server.
3. Verify the vulnerable ZIP import path against Ghost 5.58.0 and the 5.59.1 fix; no mock import endpoint.
4. Seed the original-style admin credential and production config, while keeping bootstrap secrets out of image history, process environments, logs and public assets.
5. Implement bob SSH and the exact cleanup script/ownership/sudoers boundary. Validate both the intended symlink-chain behavior and the original race behavior if it remains stable enough for deterministic E2E.
6. Add immutable versioned Flags only at verified business/permission boundaries; keep Manifest, seeded targets and Quiz answers identical.
7. Validate fresh database initialization, normal Ghost business, container restart, service isolation, healthcheck and external player paths.
8. Write concise standalone Challenge(s) only after the runtime and Flag locations are established. Do not force a Web/User/Root split if the real learning milestones do not justify it.
9. Run the complete PR checks on the final commit, then update catalog and open a draft PR. No main edits and no image publication from the feature branch.

## Explicit non-goals

- No container escape or host access.
- No mock CVE or custom arbitrary-file-read endpoint.
- No test-only Flag route.
- No extra services or artificial pages unrelated to the original target.
- No default README, writeup or process-report generation.
