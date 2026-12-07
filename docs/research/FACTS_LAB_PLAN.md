# HTB Facts — TryToPwn Lab Plan

## Status

- Status: initial single-container implementation committed; first GitHub Actions acceptance run is in progress.
- Branch: `lab/htb-facts`
- Implemented artifacts: `labs/facts/Dockerfile`, CMS configuration/bootstrap, MinIO seeding, SSH configuration, immutable Flags, player E2E and `.github/workflows/facts-e2e.yml`.
- Base: `main` at `358b4dcb9a9b258eac281dece0531dc0e2bf0290`
- Scope: one Linux Docker target; no Windows VM, D-Bus, nested virtualization, multi-host network or container escape.

## Why Facts

Facts is a compact Easy Linux machine with a genuine business application and a useful multi-service chain. It expands coverage beyond another standalone Flask/Express challenge:

1. Camaleon CMS 2.9.0 on Ruby on Rails.
2. Authenticated mass-assignment privilege escalation (CVE-2025-2304).
3. S3-backend path traversal (CVE-2026-1776) as a separately documented alternate route; do not incorrectly present the fixed local-uploader CVE-2024-46987 as the primary route.
4. MinIO S3-compatible object storage on a non-standard port, with application credentials and object discovery.
5. Encrypted SSH private-key recovery and a real OpenSSH foothold.
6. A sudo Facter custom-facts privilege boundary leading to root.

The value is the relationship between a real CMS, its object-storage configuration, an S3 bucket, SSH identity material and a host-side Ruby execution surface—not simply the presence of several CVEs.

## Evidence and discrepancies to resolve

- Independent writeups identify Camaleon CMS 2.9.0 and CVE-2025-2304. The later S3 uploader traversal is tracked as CVE-2026-1776; CVE-2024-46987 affected the local uploader and was fixed before the target release.
- The primary 0xdf reconstruction uses CVE-2025-2304 to gain CMS admin, extracts MinIO credentials from CMS settings, lists the `internal` and `randomfacts` buckets, downloads the encrypted `trivia` Ed25519 key from `internal`, cracks its passphrase (`dragonballz`) and logs in as `trivia`. The `trivia` account also runs the Rails application. The User Flag is `/home/william/user.txt` (owned by `root:william`, mode `0644`); `william` is a separate local account. CVE-2024-46987 is the older local-uploader traversal, fixed in 2.8.2; CVE-2026-1776 is the later S3-uploader traversal that bypasses that local-uploader fix. Both are alternate file-read paths and must not be blended into the primary foothold.
- Before implementation, establish one source-backed player path and document any reconstruction deviation.
- Pin Camaleon CMS 2.9.0, Ruby 3.3.7, MinIO RELEASE.2025-09-07T16-13-09Z and Facter 4.10.0 to their upstream source commits/artifacts. The MinIO release is independently identified by `mcli admin info` in a second Facts writeup; 0xdf's primary writeup confirms the service and port but does not print its version.
- The original Nginx configuration contains a stale comment referring to a LocalStack S3 API; the service fingerprint and MinIO admin output identify MinIO, so do not reproduce LocalStack.
- Host/runtime observations: Ubuntu 25.04, Ruby 3.3.7, Nginx 1.26.3, OpenSSH 9.9p1, Facter 4.10.0. The Rails service runs as `trivia` from `/opt/factsapp` and binds `127.0.0.1:3000`; Nginx proxies public HTTP to it. MinIO listens on TCP/54321 and redirects its root console to TCP/9001.
- Reproduce the observed MinIO API on TCP/54321 and the console redirect to TCP/9001. Expose only 22, 80 and 54321. Nginx proxies `/randomfacts/` to the MinIO bucket and denies listing at the bare prefix.

## Intended single-container topology

- Nginx: public HTTP entry and hostname redirect.
- Camaleon CMS: authentic Rails application and database.
- MinIO: real S3-compatible service, RELEASE.2025-09-07T16-13-09Z, API on TCP/54321 and console on TCP/9001 (not externally exposed). The exact release is corroborated by an independent machine writeup; the original primary writeup does not identify it.
- OpenSSH: real player-facing SSH service.
- Facter 4.10.0: installed host utility with the original `trivia` sudo rule (`NOPASSWD: /usr/bin/facter`) and custom-Ruby-facts behavior.

All services run in one target container or one composed target image, with a small init/supervisor only where required. No fake S3 API, fake CMS endpoints, mock SSH or simulated Facter behavior.

## Challenge / Flag proposal

Provisional only; final boundaries depend on source verification:

- Web: demonstrate the real CMS authorization flaw and recover the application-side storage/file disclosure evidence.
- User: obtain the actual SSH foothold and User Flag through the original identity/key path.
- Root: abuse the genuine Facter custom-facts sudo permission to retrieve Root Flag.

Do not add extra Flags merely for intermediate accounts or tools. Keep the number of Flags aligned with meaningful access boundaries.

## Engineering constraints

- Linux Docker only; no privileged container mode and no host namespace sharing.
- Multi-stage build, pinned source artifacts and SHA-256 checks.
- Keep image and runtime footprint measured; avoid bundling build toolchains in runtime.
- Health check must verify the real application is ready.
- Normal CMS workflows must remain usable: registration/login, public content, admin navigation, media handling and logout.
- Validate MinIO normal bucket/object behavior separately from the vulnerable player path.
- E2E must use an independent unprivileged player container and retrieve Flags through player-facing services.
- Test restart persistence, process identities, listener boundaries, file permissions and exact immutable Flag contents.
- Do not publish a GHCR image until all acceptance checks pass.

## First implementation gates

1. Use the 0xdf main chain as the fidelity baseline: Camaleon mass assignment → CMS S3 credentials → MinIO encrypted SSH key → `trivia` SSH → sudo Facter. Keep CVE-2026-1776 S3 traversal as a separately documented alternate route, not a blended path.
2. Verify upstream release/source artifacts and licensing for Camaleon CMS, MinIO and Facter.
3. Build the pinned CMS + MinIO + SSH target and use the dedicated CI to confirm startup, normal business behavior and the full player path.
4. Implement the original normal business workflows before introducing vulnerabilities.
5. Add the vulnerable stages and player-side E2E only after the above gates pass.

## Sources

- https://0xdf.gitlab.io/2026/06/06/htb-facts.html
- https://github.com/SanskariWolf/HTB-WriteUps/blob/main/Machines/Facts/writeup.md
- https://hackpuntes.com/posts/hackthebox/machines/facts-writeup/
- https://hackpuntes.com/posts/hackthebox/machines/facts-writeup/
- https://github.com/CyberWarrior9/HTB-Walkthroughs/blob/main/Facts/facts_htb_writeup.md
- https://github.com/advisories/GHSA-vgv8-5cpj-qj2f
- https://github.com/minio/minio/releases/tag/RELEASE.2025-09-07T16-13-09Z
- https://github.com/puppetlabs/facter/releases/tag/4.10.0
- https://blnknlights.github.io/htb/machines/easy/facts/facts.html (independent MinIO `mcli admin info` version observation)
- https://www.ruby-lang.org/en/news/2025/01/15/ruby-3-3-7-released/


## Implementation update — 2026-12-07

The implementation branch is now active. The source lock and Docker bootstrap are under \`labs/facts/\`; the dedicated workflow is \`.github/workflows/facts-e2e.yml\`.

The fidelity baseline is the following primary chain:

1. Camaleon CMS 2.9.0 authenticated mass assignment (CVE-2025-2304) promotes the registered account to administrator.
2. The CMS filesystem settings disclose the MinIO S3 credentials.
3. The private \`internal\` bucket contains the encrypted \`trivia\` Ed25519 key; the \`randomfacts\` bucket serves public media.
4. Recover the key passphrase and SSH as \`trivia\`. The Rails service itself also runs as \`trivia\` on loopback TCP/3000 behind Nginx.
5. Read the User Flag from \`/home/william/user.txt\`.
6. Use the real \`NOPASSWD: /usr/bin/facter\` rule and Facter custom Ruby facts to read the Root Flag.

MinIO is pinned to \`RELEASE.2025-09-07T16-13-09Z\` (Go 1.24.2 build); its API listens on TCP/54321 and its console on TCP/9001, which is not exposed. The original Nginx file has a stale LocalStack comment; the service is MinIO.

CVE-2026-1776 is tracked as a separate authenticated S3-uploader file-read alternative. CVE-2024-46987 concerns a distinct local-uploader path and is not the primary attack path.

The first implementation is committed, but it is not yet validated. The first Docker build exposed two compatibility issues: a missing Sprockets manifest and the latest `cama_contact_form` release requiring Camaleon CMS >=2.9.4. The manifest has been added, Rails pinned to 8.0.1, and the contact plugin pinned to 0.1.0 to preserve the vulnerable CMS 2.9.0 target. The next CI run is testing these fixes. It also exposed that the legacy `cama_contact_form` plugin manifest contains a JavaScript-style comment that Camaleon parses as strict JSON; the build now removes that non-functional comment from the pinned plugin manifest. Normal CMS workflows, S3 behavior, the full player path and runtime resource use remain unverified. No PR, GHCR publication or Worker deployment is claimed.


## Build compatibility findings — 2026-12-07

- The first image build reached the Rails/Camaleon install generator but failed because Camaleon CMS 2.9.0 parses bundled `app/apps/**/config/config.json` and `config/system.json` with strict `JSON.parse` while those upstream files contain JSONC comments.
- The compatibility pass now normalizes JSONC comments in the pinned CMS source tree and the two pinned gem plugin manifests before the install generator runs. It is a build-time configuration normalization only; it does not patch the vulnerable controller or alter the target's attack surface.
- The independent build is being rerun. No image, full-chain E2E pass or publication is claimed yet.
