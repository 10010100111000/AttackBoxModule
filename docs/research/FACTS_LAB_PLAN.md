# HTB Facts — TryToPwn Lab Plan

## Status

- Status: implementation and 1.1.0 acceptance complete; three independent Flags and seven knowledge questions are present. Post-main-sync independent Web-to-Root E2E passed in run `47979338121`; PR #255 is open and mergeable, awaiting final review/approval. GHCR remains unpublished.
- Branch: `lab/htb-facts`
- Implemented artifacts: `labs/facts/Dockerfile`, CMS configuration/bootstrap, MinIO seeding, SSH configuration, immutable Flags, player E2E and `.github/workflows/facts-e2e.yml`.
- Main snapshot synchronized: `main` at `c6492af8901807155d5f7e606b0932a0a6b0f912`; merge commit `f2933a4f5f99728b2b74afd373c3bab030b77f93` is in `lab/htb-facts`.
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

## Delivered Challenge / Flag design — release 1.1.0

One Lab backs two cumulative Challenges. The release contains three distinct immutable Flags and seven intermediate knowledge questions.

- **CMS Admin Flag:** the real MinIO `facts-cms` S3 Secret Key, read from Camaleon's protected site filesystem settings after the genuine Mass Assignment role escalation. The same value is then used to authenticate to MinIO; it is not a decorative or unrelated extra token.
- **User Flag:** `/home/william/user.txt`, readable from the real `trivia` SSH foothold through its existing file mode.
- **Root Flag:** `/root/root.txt`, retrieved through the actual sudo-authorized Facter 4.10.0 custom Ruby facts execution path.

The Web Challenge asks four knowledge questions about the `role` field, S3 storage, the `internal` Bucket and the SSH identity, and accepts CMS Admin and User Flags. The Linux Challenge asks three questions about the `other` permission bits, the sudo Facter executable and Facter custom facts; it reuses CMS Admin/User Flags and adds Root Flag. The original immutable 1.0.0 release manifest remains unchanged; 1.1.0 carries the expanded release.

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


## Implementation update — 2026-12-08

Release 1.1.0 extends the original two-Flag reconstruction with a real CMS Admin Flag and seven intermediate questions. The CMS Admin Flag is the actual S3 Secret Key used by the MinIO `facts-cms` user; ordinary CMS users are denied access to the protected filesystem settings, while the escalated site administrator can retrieve the exact Flag and use it to authenticate to MinIO.

- Three distinct immutable Flags: CMS Admin, User and Root. The original 1.0.0 manifest is preserved.
- Two cumulative Challenges: `facts-web` (CMS Admin + four questions + User) and `facts-linux` (CMS Admin + User + three questions + Root).
- Lab mother writeup split into CMS Admin, User and Root stages; both Challenge writeups are generated from the mother writeup and checked for drift.
- Main synchronized at `c6492af8901807155d5f7e606b0932a0a6b0f912`; merge commit `f2933a4f5f99728b2b74afd373c3bab030b77f93` is included in the working branch.
- Post-main-sync independent player Web-to-Root E2E passed: [run 47979338121](https://github.com/10010100111000/AttackBoxModule/actions/runs/47979338121). It verified the protected CMS settings boundary, exact CMS Admin Flag/S3 credential match, MinIO access, SSH User Flag and Facter Root Flag.
- Previous 1.1.0 E2E before main synchronization also passed: [run 47930025452](https://github.com/10010100111000/AttackBoxModule/actions/runs/47930025452).
- Target remains one Linux Docker container. No privileged mode, host namespace sharing, Windows VM, D-Bus, nested virtualization, multi-host network or container escape.
- Target image size: 723,546,306 bytes on the post-main-sync build; the earlier runtime sample was 486.5 MiB / 33 PIDs.
- PR [#255](https://github.com/10010100111000/AttackBoxModule/pull/255) is open and GitHub reports it mergeable. It has not been merged; GHCR publication has not occurred. No Worker deployment is claimed.

The primary player path is Camaleon CMS 2.9.0 mass assignment → protected filesystem settings / CMS Admin S3 credential Flag → MinIO internal Bucket → encrypted Ed25519 key passphrase recovery → OpenSSH trivia foothold / User Flag → sudo Facter 4.10.0 custom Ruby fact / Root Flag. CVE-2026-1776 remains a separately documented alternate file-read route, not part of the primary chain.

## Build compatibility findings — 2026-12-07

- The first image build reached the Rails/Camaleon install generator but failed because Camaleon CMS 2.9.0 parses bundled `app/apps/**/config/config.json` and `config/system.json` with strict `JSON.parse` while those upstream files contain JSONC comments.
- The compatibility pass now normalizes JSONC comments in the pinned CMS source tree and the two pinned gem plugin manifests before the install generator runs. It is a build-time configuration normalization only; it does not patch the vulnerable controller or alter the target's attack surface.
- These compatibility issues are resolved. The final target and independent player images build, the target starts healthy, and the full independent Web-to-Root E2E passes in run 47895865396. The target image remains unpublished pending the consolidated PR.
