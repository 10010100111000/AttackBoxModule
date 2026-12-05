# HTB PermX — selection and reconstruction plan

## Selection
- Platform: Hack The Box
- Machine: PermX
- OS / difficulty: Linux / Easy
- Upstream reference: https://www.hackthebox.com/machines/permx
- Primary walkthrough: https://0xdf.gitlab.io/2024/11/02/htb-permx.html
- Additional source: https://starlabs.sg/advisories/23/23-4220/
- Status: selected for independent reconstruction; primary source path and CVE mechanism verified; exact source commit, package footprint and container reproduction remain in progress

## Why this target
PermX offers a compact, authentic web-to-user-to-root path with a real LMS business application and a distinct Linux permissions lesson. It does not depend on password brute force, container escape, browser automation, or a multi-host topology.

The machine is not present as a Lab in the current main tree and no active PermX production branch or open PermX PR was found during selection.

## Source-backed attack path (not yet reproduced in this repository)
1. Discover the lms virtual host and identify the Chamilo LMS application.
2. Reproduce the genuine unauthenticated bigUpload file-upload flaw, CVE-2023-4220, using a real affected Chamilo release and its original vulnerable upload path.
3. Use the actual application configuration and credential relationship to pivot from the Web service identity to the intended local user over OpenSSH.
4. Reproduce the real setfacl / symlink abuse in the privileged ACL helper to cross the local privilege boundary.

0xdf's primary walkthrough provides stronger version evidence than the generic README banner: the exposed Chamilo changelog indicates 1.11.24, and the captured `app/config/configuration.php` header explicitly identifies Chamilo 1.11.24. STAR Labs confirms 1.11.24 is affected and that 1.11.26 was the complete fix release. The exact upstream release tag/source commit and dependency lock still must be pinned from the official repository before building. The vulnerable upload directory must exist and be writable; it is not present by default in a fresh install, so reproduce the original deployed directory state without inventing another vulnerability. The primary walkthrough documents the exact `/opt/acl.sh` script, its path-prefix and `-f` checks, and the fact that Bash `test -f` follows symlinks. Preserve this exact mechanism and also reproduce the documented failed shortcuts (e.g. direct root.txt access blocked by `/root` traversal permissions).

## Proposed TryToPwn learning checkpoints
- Web: unauthenticated upload vulnerability and the actual PHP execution boundary.
- User: configuration credential discovery and verified SSH credential reuse.
- Root: Linux ACL semantics, symbolic-link resolution, and the original privileged helper's validation boundary.

Use distinct immutable TTP{...} Flags only where each stage has a meaningful, independently retrievable objective. The exact number and placement of Flags will be decided after source inspection and player-path reproduction; do not force a Flag into every intermediate action.

## Normal business requirements
The original PermX Chamilo host exposes the LMS login page and administrator identity; the public `permx.htb` vhost is a separate static e-learning marketing template with Home/About/Courses/Contact/Team/Testimonials pages. 0xdf observed that the marketing Contact form does not actually submit form data and that several navigation links are shallow. Do not silently turn those broken original links into fabricated working services, but do not leave a visibly clickable broken route either: either preserve its observed static behavior or make unsupported nonessential controls visibly non-interactive. The Chamilo side must retain genuine LMS behavior (login, course catalogue/course pages and normal learner flows supported by the pinned release) and real database persistence; do not reduce it to an upload endpoint.

## Implementation constraints
- One Linux Docker target image; no Docker Compose.
- No privileged container, Docker socket, host namespace sharing, or container escape.
- Use real upstream Chamilo 1.11.24 source (or prove an exact upstream-equivalent commit) and pinned dependencies; no fake upload handler or payload-string matching.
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
- Chamilo 1.11.24 is a substantial legacy LMS with a large PHP dependency set; official release asset is 429,732,979 bytes compressed. CI measured 1.3 GB extracted: `vendor/` 480 MB, `app/` 263 MB, `web/` 262 MB, `main/` 131 MB and `plugin/` 35 MB. The two 257 MB public asset trees at `app/Resources/public/assets` and `web/assets` are byte-for-byte identical; keep `web/assets` and replace the app copy with a relative symlink to preserve both runtime paths while saving about 257 MB. The root `.git` directory alone is 112 MB and must not be copied into the runtime image. Next inspect MathJax font formats and remove only non-runtime vendor tests/caches after browser and LMS regression tests.
- Confirm the upstream source/license and exact vulnerable release; CVE-2023-4220 affects Chamilo releases through 1.11.24 according to the advisory, but the precise target pin must come from the original machine evidence.
- Reproduce `/opt/acl.sh` exactly from the original evidence: three arguments; path string must begin `/home/mtz/` and must not contain `..`; `[ -f "$target" ]` follows symlinks; then `/usr/bin/sudo /usr/bin/setfacl -m u:"$user":"$perm" "$target"`. Preserve the actual `mtz` NOPASSWD sudo rule, root-owned `root.txt`, and the permission boundary on `/root`. Verify ACL support and symlink semantics on the Docker filesystem. The walkthrough also reports a root cleanup job every three minutes but does not identify its script/path; do not invent one. The cron stage may be used to restore ACL permissions if source/runtime evidence for that job is found.
- The original database credential is stored in `app/config/configuration.php` and is reused by local user `mtz`; do not publish the original plaintext password in the image or docs. Generate a release-specific password and synchronize the real DB configuration and OS account password from one immutable manifest. Preserve the original relationship: Chamilo DB account password == `mtz` password == SSH password.
- Do not claim the complete upstream machine is reproduced until each stage has been exercised against the built target.

## References
- HTB machine: https://www.hackthebox.com/machines/permx
- 0xdf walkthrough: https://0xdf.gitlab.io/2024/11/02/htb-permx.html
- StarLabs advisory: https://starlabs.sg/advisories/23/23-4220/
- Additional walkthrough: https://www.brunorochamoura.com/posts/permx/
