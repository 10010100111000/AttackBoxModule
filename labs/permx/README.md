# HTB PermX

## Status

Source research and the initial attack-path design are recorded. The Lab has not yet been built, and no Docker, CI or attack-chain pass is claimed.

## Reference

- HTB: https://www.hackthebox.com/machines/permx
- Primary walkthrough: https://0xdf.gitlab.io/2024/11/02/htb-permx.html
- Secondary walkthrough: https://blog.bravosec.net/posts/HackTheBox-Writeup-PermX/
- Source/version lock: [`source-lock.json`](source-lock.json)

## Intended target

- One Linux Docker image; no Docker Compose.
- Two virtual hosts for the static `permx.htb` / `www.permx.htb` marketing site and the real Chamilo LMS at `lms.permx.htb`.
- Chamilo LMS 1.11.24 from the official upstream tag.
- Original Web → `www-data` → `mtz` SSH → root ACL/symlink path.
- Real MariaDB, Apache/PHP, OpenSSH, sudo, ACL and cron services as required by the target.

## Source and vulnerability facts

The selected Chamilo source is pinned to tag `v1.11.24`. The vulnerable upstream `BigUploadResponse::postUnsupported()` method takes the uploaded filename and moves the upload into the relative `../files/` directory without validating the extension in that method. The original machine had the destination directory present and writable; a fresh default install does not create it. The reproduction must recreate this observed deployment state, not invent a new upload implementation.

The root helper is the original `/opt/acl.sh` path-check + `test -f` + `setfacl` design. Bash `test -f` follows symbolic links, while the helper's `/home/mtz/` check is only lexical. Keep the exact helper semantics.

## Business behavior

The marketing vhost is a static HTML Codex eLEARNING template family, not a second LMS. Preserve its observed pages and navigation. The original contact form does not submit form data; do not silently replace it with a working backend. Chamilo remains a genuine LMS with its normal login, course and learner workflows backed by MariaDB.

## Challenge / Flag plan

Start with the original two meaningful Flags: `mtz` User and root. A focused Web Challenge may end at the User Flag, while a Linux Privilege Escalation Challenge continues from the same User Flag to Root. Do not add a synthetic Web Flag unless a distinct player-visible checkpoint is justified by the actual app workflow.

## Known deviations / open gates

- The original exact PHP minor and MariaDB version have not yet been verified. PHP 7.4 is the proposed legacy compatibility runtime, not a claim about the original host.
- The upstream v1.11.24 tag has no `composer.lock`; generate and commit a deterministic lock once the chosen PHP/Composer build is verified.
- The original walkthrough mentions a three-minute cleanup job but does not document its exact script or reset behavior. Do not invent it.
- The exact original static-site snapshot has not yet been recovered. HTML Codex's eLEARNING template is identified; retain its required attribution and license if reusing it.
- Measure image size and steady-state resources before optimizing. Remove only development/documentation artifacts that are not part of normal learner/admin workflows.

## Acceptance

1. Verify the official source tag and the pinned vulnerable file blob.
2. Build Chamilo from source with a committed dependency lock and run the original installer/bootstrap logic.
3. Verify normal static-site navigation and genuine LMS login/course/learner workflows.
4. Verify unauthenticated bigUpload behavior against the real Chamilo endpoint and the observed writable destination directory.
5. Verify config credential discovery and SSH as `mtz`.
6. Verify the exact sudo ACL helper and symlink-following behavior on the Docker filesystem; read Root Flag only after the actual root boundary is crossed.
7. Add immutable Flag manifest, Challenge answers, startup/health/port/business smoke CI and per-Challenge writeups.
8. Consolidate into one PR only after the Lab is complete and verified.
