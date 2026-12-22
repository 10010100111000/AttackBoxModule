# LinkVortex production plan

Status: implementation branch active. CI run 51028679897 passes the pinned image build, first-boot Ghost/MySQL initialization, component-version checks, both HTTP vhosts and exposed Git metadata, Bob SSH login with the recovered SMTP credential, exact User Flag, original Bob home/.cache/.bash_history and User Flag ownership/modes, sudo allow-list and a harmless double-symlink cleanup-boundary test, desktop Chromium public/Admin smoke, restart persistence and exact Flag contents/modes. The real CVE-2023-40028 file-read, nested-symlink disclosure of the root SSH key, Root SSH transition and Challenge authoring remain unverified.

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
