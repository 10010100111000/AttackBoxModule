# Guardian — TryToPwn Lab

**Status:** all seven Flags and the complete Guardian engineering acceptance passed on the current target commit in [CI #48360842517](https://github.com/10010100111000/AttackBoxModule/actions/runs/48360842517). Web Curriculum and generated Challenge writeup consistency also passed. Guardian target-side acceptance and main-branch image publication are complete.

- Source provenance: maintainer-only references in `source-lock.json` (Linux / Hard reconstruction)
- Plan: [Guardian Implementation Plan](../../docs/GUARDIAN_IMPLEMENTATION_PLAN.md)
- Source lock: [source-lock.json](source-lock.json)
- Merged into `main` through [PR #261](https://github.com/10010100111000/AttackBoxModule/pull/261) as `f0f0a05527bb8912e0d44674e7f2f4d999e0a984`.
- Latest full-chain CI: [#229](https://github.com/10010100111000/AttackBoxModule/actions/runs/48360842517) — passed.
- Main-branch image publication: [run #2050](https://github.com/10010100111000/AttackBoxModule/actions/runs/48366101860) — passed. Published `guardian-latest` and `guardian-sha-f0f0a05527bb`; digest `sha256:527e7c91a6efa7bffa0e983959e054136ad9393a3aa169f9226b0bd6a6569010`.

## Runtime design

`GUARDIAN_DOMAIN` defaults to the reserved `trytopwn.test` domain. A registered domain, public DNS zone, or public A record is not required. The target derives its virtual hosts from this value and writes loopback entries inside its own container. CI uses Docker network aliases for the same names. An external AttackBox/browser initially needs only `guardian.trytopwn.test`. Follow the Student Portal link on the landing page to discover `portal.guardian.trytopwn.test`; discover the Gitea virtual host from the later service clue and host-header enumeration. Add each discovered hostname to private DNS or the hosts file only when needed. Do not preconfigure all three names before starting. Keep HTTP/SSH reachable only over the lab network or VPN.

**Audit-branch teaching update:** the player-facing Challenge now supplies only the public landing hostname; the portal link and Gitea host are discovered during the exercise. The independent player E2E has been updated to perform those discovery steps instead of using hardcoded internal hostnames. This is an audit-branch-only change and has not yet passed a new full-chain CI run or been published; the current main GHCR image still reflects the earlier three-host setup.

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

There is no two-Flag limit and no fixed upper bound. The 0.1.0 versioned Manifest contains seven distinct business or privilege boundaries, all retrieved by an independent non-root player in CI #48360842517:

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

- [CI #48360842517](https://github.com/10010100111000/AttackBoxModule/actions/runs/48360842517) passed the uninterrupted seven-Flag independent player path and the complete engineering workflow.
- The same run passed normal business, real Chromium review and notice approval, lecturer course data isolation, target restart persistence, exact package revision checks, privilege-boundary smoke and vulnerable/patched PhpSpreadsheet controls.
- Runtime image: 970,726,267 bytes uncompressed (about 918.3 MiB); steady-state target memory 576.6 MiB and 127 PIDs under the 2 GiB CI limit.
- Guardian target acceptance is complete. PR #261 is merged into `main` as `f0f0a05527bb8912e0d44674e7f2f4d999e0a984`; the main-branch image build/publication workflow #48366101860 succeeded and published the immutable image digest recorded above. The later audit-branch host-discovery improvements are not part of that published image.


## Main integration

- Consolidated PR [#261](https://github.com/10010100111000/AttackBoxModule/pull/261) was merged into `main` as `f0f0a05527bb8912e0d44674e7f2f4d999e0a984`.
- The merge retains the latest Principal 1.0.0 release record and Forgot research-ready state while adding Guardian's seven-Flag Lab, curriculum mapping and writeups.
- Post-merge Web Curriculum, Writeup consistency and image build/publication workflows were triggered on the main merge commit; their results are tracked in GitHub Actions.
