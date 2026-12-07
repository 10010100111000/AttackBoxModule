# HTB Facts — TryToPwn Lab Plan

## Status

- Status: research branch opened; implementation not yet started.
- Branch: `lab/htb-facts`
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
- The primary 0xdf reconstruction uses CVE-2025-2304 to gain CMS admin, extracts MinIO credentials from CMS settings, downloads the encrypted SSH key from MinIO, cracks its passphrase and logs in as `trivia`. The S3 uploader traversal is an alternative path documented separately; it must not be conflated with the main chain.
- Before implementation, establish one source-backed player path and document any reconstruction deviation.
- Pin the actual vulnerable Camaleon release, Rails/Ruby runtime, MinIO release and Facter package version from reproducible upstream sources. Do not infer exact versions from banners alone.
- Reproduce the observed MinIO API on TCP/54321 and confirm the bucket policy/object layout from source evidence. The primary chain uses CMS-derived S3 credentials; anonymous bucket access appears in some community writeups and is not assumed without corroboration.

## Intended single-container topology

- Nginx: public HTTP entry and hostname redirect.
- Camaleon CMS: authentic Rails application and database.
- MinIO: real S3-compatible service exposed on the original non-standard target port.
- OpenSSH: real player-facing SSH service.
- Facter: installed host utility with the original sudo rule and custom-facts behavior.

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
3. Build the smallest faithful CMS + MinIO + SSH skeleton and confirm startup/resource cost.
4. Implement the original normal business workflows before introducing vulnerabilities.
5. Add the vulnerable stages and player-side E2E only after the above gates pass.

## Sources

- https://0xdf.gitlab.io/2026/06/06/htb-facts.html
- https://github.com/SanskariWolf/HTB-WriteUps/blob/main/Machines/Facts/writeup.md
- https://hackpuntes.com/posts/hackthebox/machines/facts-writeup/
- https://hackpuntes.com/posts/hackthebox/machines/facts-writeup/
- https://github.com/CyberWarrior9/HTB-Walkthroughs/blob/main/Facts/facts_htb_writeup.md
- https://github.com/advisories/GHSA-vgv8-5cpj-qj2f
