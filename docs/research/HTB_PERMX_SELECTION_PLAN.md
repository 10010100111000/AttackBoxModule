# HTB PermX — selection and reconstruction plan

## Selection
- Platform: Hack The Box
- Machine: PermX
- OS / difficulty: Linux / Easy
- Upstream reference: https://www.hackthebox.com/machines/permx
- Primary walkthrough: https://0xdf.gitlab.io/2024/11/02/htb-permx.html
- Additional source: https://starlabs.sg/advisories/23/23-4220/
- Status: selected for independent reconstruction; source and runtime verification in progress

## Why this target
PermX offers a compact, authentic web-to-user-to-root path with a real LMS business application and a distinct Linux permissions lesson. It does not depend on password brute force, container escape, browser automation, or a multi-host topology.

The machine is not present as a Lab in the current main tree and no active PermX production branch or open PermX PR was found during selection.

## Source-backed attack path (not yet reproduced in this repository)
1. Discover the lms virtual host and identify the Chamilo LMS application.
2. Reproduce the genuine unauthenticated bigUpload file-upload flaw, CVE-2023-4220, using a real affected Chamilo release and its original vulnerable upload path.
3. Use the actual application configuration and credential relationship to pivot from the Web service identity to the intended local user over OpenSSH.
4. Reproduce the real setfacl / symlink abuse in the privileged ACL helper to cross the local privilege boundary.

The exact upstream release, source commit, dependency lock, runtime requirements, configuration, and ACL helper semantics must be verified before implementation. Do not infer the exact Chamilo release from a broad 1.11.x banner or assume every community writeup is accurate.

## Proposed TryToPwn learning checkpoints
- Web: unauthenticated upload vulnerability and the actual PHP execution boundary.
- User: configuration credential discovery and verified SSH credential reuse.
- Root: Linux ACL semantics, symbolic-link resolution, and the original privileged helper's validation boundary.

Use distinct immutable TTP{...} Flags only where each stage has a meaningful, independently retrievable objective. The exact number and placement of Flags will be decided after source inspection and player-path reproduction; do not force a Flag into every intermediate action.

## Normal business requirements
Chamilo is a real Learning Management System. Preserve a coherent subset of genuine learner-facing and administrator workflows rather than creating a single upload-only shell. Inspect the original version's landing/login/course catalogue/course pages and any administrator flows exposed by the chosen release. Only keep UI controls that have a working, credible business action; disable unsupported nonessential links instead of leaving obvious 404/503 pages. Do not invent unrelated modules.

## Implementation constraints
- One Linux Docker target image; no Docker Compose.
- No privileged container, Docker socket, host namespace sharing, or container escape.
- Use real upstream Chamilo source and a pinned affected version; no fake upload handler or payload-string matching.
- Keep the original vulnerable endpoint and its genuine validation/permission behavior.
- Run all services inside one target container only if the authentic service topology requires them.
- Measure image size, startup time, steady-state memory and PID count.
- Worker deployment is out of scope.

## Acceptance gates
1. G1: verify upstream source, exact version, CVE mechanism, license, dependency footprint and any deviations.
2. G2: implement and exercise normal Chamilo business workflows from the player-visible UI.
3. G3: reproduce each intended vulnerability and privilege boundary with real components; place Flags at meaningful points.
4. G4: add immutable Flag manifest/initialization/Challenge answer synchronization and Lab-specific build, startup, health, port and business smoke CI.
5. G5: write Challenge briefs and one Lab writeup master from verified behavior; sync per-Challenge writeups from the master.
6. G6: update README, catalog and generated coverage reports; consolidate into one PR only after the Lab is complete and verified.

Routine PR CI follows the repository's current policy: build/start/health/ports/Flag initialization and normal business paths. Any player-side exploit validation is recorded separately and must not be mislabeled as smoke CI.

## Risks / open questions
- Chamilo is a substantial LMS; source reuse and a trimmed-but-authentic deployment must be measured before committing to the image footprint.
- Confirm the upstream source/license and exact vulnerable release; CVE-2023-4220 affects Chamilo releases through 1.11.24 according to the advisory, but the precise target pin must come from the original machine evidence.
- Verify the sudo ACL helper exactly, including ownership, symlink handling, environment, and the required filesystem semantics in Docker.
- Confirm the original machine's credential reuse path and SSH account setup without relying on hardcoded fake credentials.
- Do not claim the complete upstream machine is reproduced until each stage has been exercised against the built target.

## References
- HTB machine: https://www.hackthebox.com/machines/permx
- 0xdf walkthrough: https://0xdf.gitlab.io/2024/11/02/htb-permx.html
- StarLabs advisory: https://starlabs.sg/advisories/23/23-4220/
- Additional walkthrough: https://www.brunorochamoura.com/posts/permx/
