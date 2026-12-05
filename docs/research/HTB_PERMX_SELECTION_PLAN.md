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

0xdf's primary walkthrough provides stronger version evidence than the generic README banner: the exposed Chamilo changelog indicates 1.11.24, and the captured `app/config/configuration.php` header explicitly identifies Chamilo 1.11.24. STAR Labs confirms 1.11.24 is affected and that 1.11.26 was the complete fix release. The official v1.11.24 release archive is pinned by SHA-256 and contains the original composer.lock and vendor/autoload.php; use that release package rather than generating a new lock from the Git tag. The vulnerable upload directory must exist and be writable; it is not present by default in a fresh install, so reproduce the original deployed directory state without inventing another vulnerability. The primary walkthrough documents the exact `/opt/acl.sh` script, its path-prefix and `-f` checks, and the fact that Bash `test -f` follows symlinks. Preserve this exact mechanism and also reproduce the documented failed shortcuts (e.g. direct root.txt access blocked by `/root` traversal permissions).

## Proposed TryToPwn learning checkpoints
- Web: unauthenticated upload vulnerability and the actual PHP execution boundary.
- User: configuration credential discovery and verified SSH credential reuse.
- Root: Linux ACL semantics, symbolic-link resolution, and the original privileged helper's validation boundary.

Use distinct immutable TTP{...} Flags only where each stage has a meaningful, independently retrievable objective. The exact number and placement of Flags will be decided after source inspection and player-path reproduction; do not force a Flag into every intermediate action.

## Normal business requirements
The original PermX Chamilo host exposes the LMS login page and administrator identity; the public `permx.test` vhost is a separate static e-learning marketing template with Home/About/Courses/Contact/Team/Testimonials pages. 0xdf observed that the marketing Contact form does not actually submit form data and that several navigation links are shallow. Do not silently turn those broken original links into fabricated working services, but do not leave a visibly clickable broken route either: either preserve its observed static behavior or make unsupported nonessential controls visibly non-interactive. The Chamilo side must retain genuine LMS behavior (login, course catalogue/course pages and normal learner flows supported by the pinned release) and real database persistence; do not reduce it to an upload endpoint.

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

## Verified upstream source and release evidence (2026-12-05)

- Official repository: `chamilo/chamilo-lms`, annotated tag `v1.11.24`, peeled commit `5add3c5cf3691da1590d7488ebdf934a2b32b9dc`.
- Official tag's vulnerable file: `main/inc/lib/javascript/bigupload/inc/bigUpload.php`, blob `70315b4a92444bc2d29e2f62a5f0fb2165d32de7`.
- `BigUploadResponse::MAIN_DIRECTORY` is `../files/`. `postUnsupported()` reads `$_FILES['bigUploadFile']['name']` and calls `move_uploaded_file($tempName, $this->getMainDirectory().$name)`; this method does not perform an extension/content validation before moving the upload.
- The upstream tag's `composer.json` is blob `30bdca120f9e079b98913d4c8a7736e125daee01`, declares GPL-3.0 and `php: ^7.2`, and requires a substantial legacy dependency set.
- The official `v1.11.24` Git tag does not contain `composer.lock`, but the official release archive does: `composer.lock` SHA-256 `55caa1827c78bf16c76d69f30d36b41d4e7f1c040c47e71557ea704f4d605824`, plus a populated `vendor/autoload.php`. The official archive is the correct source for this reconstruction because the original host also had `composer.lock` and `vendor/`. `composer install --no-dev` was verified with PHP 7.4.33 / Composer 2.8.12 and made no package changes. Do not regenerate the dependency graph or run `composer update`.
- The official GitHub release tar.gz is 429,732,979 bytes (SHA-256 `231ce57fd5704ba9b8d977651715ad38970e4d754079bb7222575911221354ad`) and expands to about 1.3 GB. Use this pinned archive, then apply only measured safe reductions: remove `.git` history (112 MB), vendor test fixtures (54 MB), and the byte-identical duplicate `app/Resources/public/assets` tree by replacing it with a relative symlink to `web/assets` (about 257 MB saved). Keep runtime libraries/assets until browser and LMS regression tests prove a subset unused.
- STAR Labs confirms CVE-2023-4220 affects Chamilo through 1.11.24 and the fixed release is 1.11.26. Do not upgrade the vulnerable application beyond 1.11.24.

## Verified original runtime and virtual-host layout

- The primary walkthrough records Ubuntu 22.04.4 LTS, Apache 2.4.52 and OpenSSH 8.9p1. It does not establish the exact PHP minor or MariaDB version. PHP 7.4 is a proposed legacy-compatible runtime, not an observed fact about the original host.
- `permx.test` and `www.permx.test` return the same static e-learning marketing pages. `lms.permx.test` serves the Chamilo login page. The public marketing site includes `index.html`, `about.html`, `courses.html`, `contact.html`, `team.html`, `testimonial.html` and `404.html` plus CSS/JS/images.
- The static marketing site is from the HTML Codex eLEARNING template family. Its official free-template license is CC BY 4.0 and requires retaining the visible `Designed by HTML Codex` credit. Do not remove the attribution. The exact original PermX snapshot has not yet been recovered, so do not claim that a random public GitHub fork is byte-for-byte original.
- The original marketing Contact form sends a GET without transmitting the form fields. The other pages are static. Preserve that observed behavior; do not invent a contact backend.
- The LMS login page identifies administrator Davis Miller (`admin@permx.test`). Chamilo itself must remain a real LMS with its normal login/course/learner workflows and persistent MariaDB data.

## Exact Web and Root mechanisms

- The unauthenticated upload endpoint is `/main/inc/lib/javascript/bigupload/inc/bigUpload.php?action=post-unsupported`. The uploaded file is served from `/main/inc/lib/javascript/bigupload/files/` and executes as `www-data` under the original Apache/PHP configuration.
- Important deployment precondition: the `files/` destination directory is not created by a fresh default install, but it was present and empty on the original machine. Create that directory as part of the reconstructed machine's deployed state and make it writable by the Web service identity. Keep the upstream vulnerable PHP endpoint unchanged. Do not substitute a custom upload endpoint or add CVE-2023-3368 as an unrequested prerequisite.
- The Chamilo `app/config/configuration.php` contains the DB host/name/user/password. The original `chamilo` DB credential is reused by local account `mtz`; the walkthrough demonstrates that it works with OpenSSH. Use a release-specific password shared between the real DB account and `mtz`, seeded from one immutable credential manifest. Never copy the original public walkthrough password into the image.
- Original `/opt/acl.sh` checks exactly three arguments, applies a lexical `/home/mtz/*` prefix / `..` check, uses Bash `[ ! -f "$target" ]`, then calls `/usr/bin/sudo /usr/bin/setfacl -m u:"$user":"$perm" "$target"`. The `-f` test follows symlinks, so an in-home symlink passes the file test while the ACL operation affects its target. Preserve this exact helper and sudo rule rather than replacing it with a generic sudoers misconfiguration.
- The original `mtz` account is UID/GID 1000, home `/home/mtz` mode 0750. The User Flag is `root:mtz` mode 0640. `/root` is not traversable by `mtz`; giving an ACL to `/root/root.txt` alone does not make the path accessible. Root is reached by abusing the helper against an appropriate root-owned file such as `/etc/passwd`.
- The walkthrough notes a cleanup job that runs every three minutes but does not reveal its script or exact reset behavior. Do not invent an approximation and claim it is original. Record this as a known deviation unless the exact job is recovered.

## Challenge and Flag policy for this Lab

- Preserve the original two meaningful checkpoints first: User (`mtz`) and Root. A focused Web Challenge may end at the User Flag; an integrated Linux Privilege Escalation Challenge may reuse the same User Flag and continue to Root.
- Do not automatically add a Web Flag at the `www-data` foothold. Add one only if the actual normal Chamilo workflow contains a distinct, useful, player-visible checkpoint that does not require API discovery or an artificial Flag-only endpoint.
- The `mtz` password is discovered through the real Chamilo configuration file and reused over SSH. Do not hardcode the original walkthrough's password.

## Current implementation boundary

`labs/permx/source-lock.json` and `labs/permx/README.md` now record the pinned official release archive, exact vulnerable source, observed target layout, footprint and safe optimization candidates, licensing and acceptance gates. No Dockerfile, runtime image, business smoke, ACL validation or player-side attack-chain pass has been claimed yet.
