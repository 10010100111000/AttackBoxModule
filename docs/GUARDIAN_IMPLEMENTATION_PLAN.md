# Guardian — Lab Implementation Plan

**Status:** seven-Flag independent full-chain E2E and the complete engineering workflow passed; Challenge/writeup and final release documentation synchronization remain  
**Lab slug:** `guardian`  
**Selection date:** 2026-12-08  
**Last updated:** 2026-12-09

## Current progress — 2026-12-09

The work is consolidated on `lab/guardian-release-prep` and remains synchronized with the current `main` baseline. No PR has been created and no image has been published.

### Verified player-side objectives

- [CI #48241833850](https://github.com/10010100111000/AttackBoxModule/actions/runs/48241833850): the independent non-root player completed the uninterrupted seven-Flag path and matched every value against the versioned Manifest: Chat IDOR, Lecturer session, Admin action, Web identity, Jamil, Mark and target-container Root.
- The same workflow passed normal university business, real Chromium notice review, lecturer course ownership isolation, exact Ubuntu package revisions, privilege-boundary smoke, restart persistence, and the genuine PhpSpreadsheet 3.7.0 vulnerable / 3.8.0 patched controls.
- Runtime image: 970,722,035 bytes uncompressed; steady-state memory 584.4 MiB and 126 PIDs under the 2 GiB CI limit.
- Earlier segmented runs [#48167363705](https://github.com/10010100111000/AttackBoxModule/actions/runs/48167363705) and [#48171757711](https://github.com/10010100111000/AttackBoxModule/actions/runs/48171757711) are retained as historical stage-level evidence. They are superseded by the successful full-chain run.

### Remaining release preparation

- Expand the Challenge from three to seven Quiz objectives, using the exact values in `flags/releases/0.1.0.json`.
- Expand the Lab writeup mother稿 to all seven verified stages, update `writeup-challenges.json`, and regenerate the Challenge writeup.
- Synchronize the catalog, source lock, inventory and generated Web skill coverage; pass the Web curriculum and writeup consistency workflows on the final commit.
- Perform the final diff / security / documentation review, then create one consolidated PR. Do not merge or publish the image without explicit release approval.

### Current CI

- [CI #220](https://github.com/10010100111000/AttackBoxModule/actions/runs/48241833850) — **passed** on commit `b1d76577f5f4e69a4e24500a873a6d23d5deae87`. This includes the complete seven-Flag player E2E, normal business, browser review, course isolation and restart replay.
- [Web curriculum CI #48242288611](https://github.com/10010100111000/AttackBoxModule/actions/runs/48242288611) — failed because the catalog still referenced the earlier segmented run while the inventory evidence row was being synchronized. The catalog and inventory are being updated to reference the successful full-chain run.

Only mark a candidate Flag passed when an independent, non-privileged player obtains the exact Manifest value through the intended network-facing route. Keep engineering health, seed, ACL and container-internal checks separate from player-side evidence.

## 1. Selection and documented attack path

Guardian is selected from the existing frozen candidate inventory. No new source candidate is being added.

The documented path is a multi-stage university-portal attack chain:

1. Student portal account and normal university workflows.
2. Chat IDOR exposes a staff credential used by Gitea.
3. Gitea source disclosure reveals portal configuration and dependency details.
4. Assignment upload reaches the genuine PhpSpreadsheet 3.7.0 HTML writer; an XLSX sheet title reaches vulnerable navigation output and produces stored XSS (CVE-2025-22131).
5. A real browser review process performs lecturer/admin user interaction; session theft and the documented CSRF boundary enable an administrator action.
6. An admin report include path can be reached through PHP Filter Chain Injection to obtain the web-service identity.
7. Database hash recovery leads to jamil SSH.
8. A writable Python utility boundary pivots to mark; the custom safeapache2ctl wrapper's LoadModule validation flaw reaches target-container root.

The reference machine uses the familiar User and Root filesystem flags. **TryToPwn is not restricted to those two flags.** A Lab may expose any number of independent flags when they represent meaningful business objects, data-access boundaries, account roles or privilege transitions. Do not force a flag into every technical step, and do not preserve a two-flag limit merely because the source machine used two.

## 2. Source-first findings

### Original application

The original portal is a custom PHP application. Its source is exposed through the target's Gitea instance; a publicly distributable upstream source repository was not verified. Reconstruct normal university business from documented behavior. Do not claim byte-for-byte reproduction.

### Genuine vulnerable dependency
- phpoffice/phpspreadsheet 3.7.0
- CVE-2025-22131 / GHSA-79xx-vf93-p7cx
- Advisory: https://github.com/PHPOffice/PhpSpreadsheet/security/advisories/GHSA-79xx-vf93-p7cx
- Use the actual PhpSpreadsheet HTML writer and multi-sheet XLSX parsing. Do not replace it with a hand-written XSS response.
- Add a 3.8.0 patched control proving the fixed behavior.
- PhpWord is used for DOCX handling; its exact original locked version is not established. Pin a compatible release as an implementation choice and disclose this.

### Other service fingerprints
Public writeups identify Ubuntu 22.04 family, Apache 2.4.52, OpenSSH 8.9p1 Ubuntu package line and MySQL 8.0.43. Exact original Gitea release and PHP patch version are not independently established. Pin compatible versions and label them implementation choices.

### Reuse
- Titanic Lab provides a real Gitea 1.22.1 binary, local-only listener, API-based repository seeding and Apache reverse-proxy pattern. Reuse only generic service patterns, not Titanic application logic.
- CampusHub is a reviewed lightweight PHP portal reference for layout patterns only. Do not copy its business logic or vulnerabilities.
- No large third-party university-management suite will be imported.

### Custom safeapache2ctl
The original safeapache2ctl is target-specific C code, not an upstream package. Public reverse-engineering material documents its validation and LoadModule parsing flaw. Reconstruct the documented behavior in a small compiled C utility, and clearly disclose it as a behavior-level reconstruction, not the original binary. The exploit must use the real Apache module loader; no fake command, fake API or test-only privilege shortcut.

## 3. Target architecture

One Linux Docker image and one target container:
- TCP/22: OpenSSH
- TCP/80: Apache virtual hosts

Internal-only:
- MySQL bound to loopback.
- Gitea bound to loopback and reverse-proxied through Apache.
- PHP application served by Apache.
- Real headless browser review process with authenticated lecturer/admin sessions.

No privileged container, Docker socket, host mounts, host networking, NET_ADMIN, nested Docker, container escape or Worker deployment. Root means target-container UID 0 only.

## 4. Normal business scope

- Public university landing page, admissions/contact and student login.
- Student dashboard, courses, grades, profile and persisted chat.
- Assignment listing, real file upload and submission history.
- Lecturer dashboard, assignment review and grading.
- Notice board with author, approval and publication state.
- Admin dashboard, user management and report navigation.
- Real Gitea login and repository browsing.

All visible navigation and forms must connect to real PHP routes and MySQL data. Distinguish documented original behavior from reasonable reconstruction.

## 5. Planned implementation files

- Apache virtual hosts for `guardian.${GUARDIAN_DOMAIN}`, `portal.guardian.${GUARDIAN_DOMAIN}` and `gitea.guardian.${GUARDIAN_DOMAIN}`.
- PHP app with student, lecturer and admin roles.
- MySQL schema and deterministic seed data.
- Official Gitea binary and seeded repositories.
- Composer lock with PhpSpreadsheet 3.7.0 and compatible PHP dependencies.
- Pinned Chromium/Playwright for real review workflow.
- OpenSSH accounts and sudo policy for jamil and mark.
- Reconstructed safeapache2ctl C source and compiled binary.
- Versioned multi-flag manifest, target initialization and consistency tests.
- Healthcheck, entrypoint and independent attacker tests.

## 6. Flag and Challenge design

One cumulative Challenge, slug `guardian`, bound to Lab `guardian`. The Challenge may contain multiple Quiz stages. **There is no fixed Flag count or two-Flag ceiling.**

The current design has seven candidate milestones, each tied to an actual object or identity boundary:

| Stage | Candidate flag location | What the player must establish |
|---|---|---|
| Chat IDOR | Seeded private message record in `guardiandb.messages` | Read a conversation pair the authenticated student does not belong to |
| Lecturer session | Lecturer-only workspace content | Obtain and use a genuine lecturer browser session through the stored-XSS review path |
| Admin action | Admin-only system report content | Cause the real administrator browser to perform the CSRF-protected account action and access the resulting admin view |
| Web identity | Root-owned, `www-data`-readable file under `/var/lib/guardian` | Reach the genuine PHP Filter Chain Injection and execute as the web-service account |
| jamil | `/home/jamil/user.txt` | Recover the actual account credential/hash path and authenticate through OpenSSH |
| mark | `/home/mark/mark.txt` | Cross the real sudo/Python import write boundary and become mark |
| Root | `/root/root.txt` | Use the reconstructed safeapache2ctl behavior and actual Apache module loading to reach target-container UID 0 |

All seven milestones have now passed independent player-side retrieval in CI #48241833850. Keep a stage only while its corresponding route, object or OS boundary remains real and the exact Manifest value is obtainable through the player's network-facing interaction. If a candidate is artificial, redundant or collapses into another boundary, change or remove it rather than adding a fake endpoint. Additional stages may be added if real, distinct boundaries emerge.

Use one versioned manifest for all active values. The target initialization must place each flag in its declared storage location; database-seeded flags must be written by the normal seed path. All Challenge Quiz answers that refer to a flag must use the exact same versioned value. Rebuilding and restarting a release must not rotate values. Never generate flags at runtime through Worker.

## 7. Acceptance

1. Every component has an exact pin, source URL and license; uncertain original versions are labelled implementation choices.
2. Multi-stage image, one target container, healthcheck.
3. Normal student, lecturer, admin, Gitea and upload flows work.
4. Actual PhpSpreadsheet 3.7.0 HTML writer reproduces the vulnerable behavior; 3.8.0 control is fixed.
5. Real browser executes stored XSS and performs the review interaction.
6. Independently verify each active flag stage from the player side. The full path includes IDOR -> Gitea -> stored XSS/CSRF -> PHP filter chain -> database hash -> SSH jamil -> mark -> safeapache2ctl -> target-container Root.
7. Manifest, target initialization, all Quiz answers and restart persistence match for every active flag.
8. Update curriculum and skill coverage from the actually validated stages; do not mark a merely planned or smoke-tested stage as exploited.

Do not claim a stage passed until tested against the built image. Follow AGENTS.md and docs/LAB_PRODUCTION_PLAYBOOK.md; full player E2E and the required engineering gates must target the final PR commit.
