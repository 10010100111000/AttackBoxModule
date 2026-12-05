# HTB PermX

## Status

> **PAUSED — 2026-12-05**. Implementation is intentionally on hold because the official Chamilo 1.11.24 release expands to about 1.3 GB and the current learning objectives do not justify the runtime/image footprint. Do not continue Docker implementation, image builds, Challenge finalization, or PR preparation until the user explicitly resumes this Lab. Preserve all research, source locks, scripts, manifests, and Challenge drafts as-is.

Source/package research is complete enough to resume later. The Lab has not been built; no Docker, normal-business, ACL, attack-chain or CI pass is claimed.

Source and package research are complete enough to begin the container implementation. The official Chamilo release package, version, vulnerable handler, Composer lock and vendor payload have been verified. The Lab has not yet been built; no Docker, normal-business, ACL, attack-chain or CI pass is claimed.

## Reference

- HTB: https://www.hackthebox.com/machines/permx
- Primary walkthrough: https://0xdf.gitlab.io/2024/11/02/htb-permx.html
- Vulnerability advisory: https://www.starlabs.sg/advisories/23/23-4220/
- Source/version and footprint lock: [`source-lock.json`](source-lock.json)

## Pinned application package

- Chamilo LMS official release `v1.11.24`.
- Official release archive SHA-256: `231ce57fd5704ba9b8d977651715ad38970e4d754079bb7222575911221354ad`.
- The official release archive includes `composer.lock` and `vendor/autoload.php`; use this archive rather than generating a fresh dependency lock from the Git tag.
- The package's `composer install --no-dev` was checked on PHP 7.4.33 / Composer 2.8.12. It completed with no package changes. This validates dependency/platform compatibility, not full application startup.
- The upstream Git tag itself has no `composer.lock`; do not run an unpinned `composer update` during each image build.

## Intended target

- One Ubuntu 22.04-based Linux Docker image; no Docker Compose.
- Public static marketing site on `permx.test` and `www.permx.test`.
- Real Chamilo LMS on `lms.permx.test`, backed by MariaDB.
- Apache/PHP 7.4, OpenSSH, sudo, ACL and cron in the same container.
- Original path: Web upload as `www-data` → config credential reuse → SSH `mtz` → sudo ACL/symlink helper → root.

## Real vulnerability conditions

The upstream Chamilo 1.11.24 `BigUploadResponse::postUnsupported()` method reads the uploaded filename and calls `move_uploaded_file()` into the relative `../files/` directory without extension/content validation in that method. The original target had `/main/inc/lib/javascript/bigupload/files/` present and writable. A fresh default install does not create it, so recreate this observed deployed directory state while leaving the upstream endpoint unchanged.

The root path uses the original `/opt/acl.sh` helper and its lexical `/home/mtz/` prefix check, `..` rejection, Bash `test -f` check and `setfacl` call. `test -f` follows symbolic links; preserve the exact behavior and verify it on the Docker filesystem.

## Normal business behavior

The marketing site is the HTML Codex eLEARNING template. The source mirror and pinned commit are recorded in `source-lock.json`; retain `LICENSE.txt`, `READ-ME.txt` and the visible HTML Codex credit/backlink under CC BY 4.0. Preserve all original pages and navigation. The Contact form has no named fields or method/action. Keep it visibly unavailable rather than inventing a contact backend. Join Now and course-card links are mapped to the local courses page.

Chamilo must remain the genuine upstream LMS, not a custom upload-only page. Keep its normal login, course catalogue, course pages, learner tools and MariaDB persistence. Exercise visible navigation and normal learner/admin workflows; do not leave clickable controls that lead to obvious 404/503 responses.

## Challenge and Flag plan

Start with the original two meaningful checkpoints: `mtz` User and Root. A focused Web Challenge may stop at the User Flag; a Linux Privilege Escalation Challenge may reuse that same User Flag and continue to Root. Do not add a synthetic Web Flag solely to increase the count.

## Image-size strategy

The official archive expands to about 1.3 GB. CI confirmed that `app/Resources/public/assets` and `web/assets` are byte-for-byte identical; after all install/build steps, the former can become a relative symlink to the latter, saving about 257 MB while preserving both paths. Remove the bundled `.git` history and vendor test fixtures (about 54 MB). Keep runtime assets such as MathJax, mPDF fonts, ExifTool metadata, language files, icons and H5P until regression tests prove a specific subset is unused.

## Known gaps

- The original exact PHP minor and MariaDB version are not established. PHP 7.4.33 is a tested compatibility choice, not a claim about the original host.
- The walkthrough mentions a cleanup job every three minutes but does not document its script or reset behavior. Do not invent it.
- Full Chamilo installer bootstrap, course seeding, Apache vhosts, container startup, ACL semantics, SSH path, business flows and final image size remain to be implemented and tested.

## Acceptance

1. Build from the official release archive and verify its SHA-256 and Chamilo version.
2. Apply only safe, measured image reductions and verify both asset paths still work.
3. Initialize Chamilo through its real installer/bootstrap logic and seed normal LMS data through native Chamilo APIs.
4. Exercise marketing pages and normal Chamilo login/course/learner/admin flows.
5. Verify the unauthenticated bigUpload endpoint and original writable destination directory.
6. Verify config credential discovery and SSH as `mtz`.
7. Verify the exact sudo ACL helper, symlink-following behavior and root boundary.
8. Add immutable User/Root Flags, Challenge answers, Lab smoke CI and per-Challenge writeups.
9. Consolidate into one PR only after the Lab is complete and verified.
