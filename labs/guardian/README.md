# Guardian — TryToPwn Lab

**Status:** all seven Flags and the complete engineering workflow passed in [CI #48245098400](https://github.com/10010100111000/AttackBoxModule/actions/runs/48245098400). Web Curriculum and generated Challenge writeup consistency also passed. The branch is synced with latest main; final merge-commit checks and PR review remain.

- Source provenance: maintainer-only references in `source-lock.json` (Linux / Hard reconstruction)
- Plan: [Guardian Implementation Plan](../../docs/GUARDIAN_IMPLEMENTATION_PLAN.md)
- Source lock: [source-lock.json](source-lock.json)
- Active work branch: `lab/guardian-release-prep`
- Latest full-chain CI: [#221](https://github.com/10010100111000/AttackBoxModule/actions/runs/48245098400) — passed.

## Runtime design

`GUARDIAN_DOMAIN` defaults to the reserved `trytopwn.test` domain. A registered domain, public DNS zone, or public A record is not required. The target derives its virtual hosts from this value and writes loopback entries inside its own container. CI uses Docker network aliases for the same names. An external AttackBox/browser can use the platform's private DNS or map the three hostnames to the target's private lab IP in its hosts file. Keep HTTP/SSH reachable only over the lab network or VPN.

One Ubuntu 22.04 Docker image and one target container:

- Apache virtual hosts: `guardian.trytopwn.test`, `portal.guardian.trytopwn.test`, `gitea.guardian.trytopwn.test`
- PHP 8.1 application and MySQL 8.0.43
- Real Gitea 1.22.1 binary
- PhpSpreadsheet 3.7.0 and PhpWord 1.3.0
- Real Playwright 1.50.0 Chromium review process
- OpenSSH, a writable Python utility boundary and a behavior-level `safeapache2ctl` C reconstruction

MySQL and Gitea bind to loopback; only HTTP and SSH are exposed. No privileged mode, Docker socket, host mount, host networking, nested Docker, container escape or Worker deployment is in scope.

## Normal business

The current portal implements and smoke-tests:

- Public university landing page and student sign-in/help
- Student dashboard, courses, grades, profile and persisted chat
- Assignment listing, real XLSX upload and submission persistence
- Lecturer workspace, submission queue and genuine PhpSpreadsheet HTML preview
- Lecturer notice creation and administrator review
- Admin dashboard, report navigation and notice queue
- Private Gitea portal-source repository, authenticated with the credential disclosed through the chat IDOR
- Public Gitea landing-source repository used for university reference material

The engineering workflow verifies student/lecturer/admin route boundaries, private-repository anonymous denial, course-level submission isolation, actual Chromium navigation to a Gitea-hosted HTML reference, administrator approval, and successful re-check after a target-container restart. The reviewer persists the submission review state, so restart does not replay old submissions before processing new notices.

## Seven verified Flag objectives

There is no two-Flag limit and no fixed upper bound. The 0.1.0 versioned Manifest contains seven distinct business or privilege boundaries, all retrieved by an independent non-root player in CI #48241833850:

1. `chat_idor` — unauthorized private conversation data
2. `lecturer_session` — lecturer-only workspace after real browser session theft
3. `admin_action` — administrator-only report after real same-site CSRF account creation
4. `web_identity` — `www-data` execution through the PHP Filter Chain report include
5. `jamil` — OpenSSH user identity
6. `mark` — Mark identity after the writable Python utility boundary
7. `root` — target-container UID 0 after real Apache module loading

Each value is stored in `flags/releases/0.1.0.json` and mirrored to its declared target location. Startup does not generate or rotate Flags. The final Challenge contains seven Quiz answers that must match the Manifest byte-for-byte.

## Evidence and reconstruction boundaries

- The original PHP portal source was observed in the target's Gitea instance; no publicly distributable upstream source repository was verified. Ordinary portal business is reconstructed from public behavior.
- PhpSpreadsheet 3.7.0 is the genuine vulnerable release for CVE-2025-22131. The successful workflow verifies the actual XLSX HTML Writer behavior, real Chromium stored-XSS execution and Lecturer session theft; the paired 3.8.0 control verifies that the same class of value is escaped.
- The original Gitea version is not established by reviewed public sources. Gitea 1.22.1 is an explicit implementation pin, not a claim about the original host.
- `safeapache2ctl` is target-specific C code. The original binary/source is not publicly available; this implementation is a behavior-level reconstruction, not the original binary.
- The review worker uses real Chromium sessions. It does not read or inject Flags.

## Final full-chain acceptance

- [CI #48241833850](https://github.com/10010100111000/AttackBoxModule/actions/runs/48241833850) passed the uninterrupted seven-Flag independent player path and the complete engineering workflow.
- The same run passed normal business, real Chromium review and notice approval, lecturer course data isolation, target restart persistence, exact package revision checks, privilege-boundary smoke and vulnerable/patched PhpSpreadsheet controls.
- Runtime image: 962,992,442 bytes uncompressed (about 918.3 MiB); steady-state target memory 581.9 MiB and 123 PIDs under the 2 GiB CI limit.
- The branch has been synchronized with current main, preserving the newer Forgot research and curriculum changes. No PR has been created and no GHCR image has been published. Final merge-commit CI and PR review remain.


## Documentation and main synchronization

- [Web Curriculum #48244796652](https://github.com/10010100111000/AttackBoxModule/actions/runs/48244796652) passed catalog, inventory and generated skill coverage validation.
- [Writeup consistency #48245098309](https://github.com/10010100111000/AttackBoxModule/actions/runs/48245098309) passed the seven-stage writeup mapping and generated Challenge output.
- The branch sync preserves main's Forgot research plan, candidate shortlist, and Host-header / Web Cache Deception skill backlog. Final CI will run again on the synchronized merge commit.
