# Guardian — TryToPwn Lab

**Status:** engineering smoke passed; independent multi-stage player-path acceptance is still pending. Do not merge or publish yet.

- Source provenance: maintainer-only references in `source-lock.json` (Linux / Hard reconstruction)
- Plan: [Guardian Implementation Plan](../../docs/GUARDIAN_IMPLEMENTATION_PLAN.md)
- Source lock: [source-lock.json](source-lock.json)
- Latest engineering smoke: https://github.com/10010100111000/AttackBoxModule/actions/runs/48171757711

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

The engineering smoke also verifies student/lecturer/admin route boundaries, private-repository anonymous denial, actual Chromium navigation to a Gitea-hosted HTML reference, administrator approval, and successful re-check after a target-container restart. Lecturer/admin role logins in this smoke are normal-business checks only; they do not count as retrieving the lecturer or administrator Flags.

## Flag policy

**There is no two-Flag limit and no fixed upper bound.** The current versioned manifest contains seven candidate milestones:

1. `chat_idor` — unauthorized private conversation data
2. `lecturer_session` — lecturer-only workspace after a real browser session is obtained
3. `admin_action` — administrator-only report after a real CSRF action
4. `web_identity` — the `www-data` execution identity
5. `jamil` — OpenSSH user identity
6. `mark` — mark identity after the Python utility boundary
7. `root` — target-container UID 0

These are candidate objectives, not seven completed player paths. The engineering CI confirms the versioned values, seeded data and file ownership/ACL boundaries. The independent player-facing smoke retrieves the chat IDOR Flag, accesses the private Gitea source, recovers the disclosed SSH account password offline, authenticates over real OpenSSH as Jamil, and retrieves the exact `/home/jamil/user.txt` value matching the versioned Manifest. A separate SSH player test now also retrieves the exact Mark Flag through the writable Python import boundary. The real Chromium reviewer now executes the stored XLSX content, confirmed by an independent callback in CI #48171757711. This verifies browser-side XSS execution, but not lecturer session theft or retrieval of the Lecturer Flag. Administrator and web-identity paths remain unverified. Mark Flag retrieval passes through the writable Python import boundary. Root module loading is exercised, but its player test currently fails because the test harness deletes its temporary Root Flag file and then attempts a second read; do not mark Root passed. Normal lecturer/admin logins are not accepted as substitutes for the XSS session-theft and CSRF paths. The jamil-to-mark sudo dispatcher and the mark-only safeapache2ctl sudo rule now pass boundary smoke, but the writable Python import pivot and Apache module load have not passed player-side E2E.

Keep a Flag only when it represents a real business object or privilege boundary and can be obtained through the player's network-facing interaction. Do not add artificial flags merely to increase the count. Further stages may be added when additional distinct boundaries are implemented and verified.

The versioned values are stored in `flags/releases/0.1.0.json` and mirrored to target initialization locations. Startup must not generate or rotate them. Challenge Quiz answers will be added and synchronized only after the active player paths are verified.

## Evidence and reconstruction boundaries

- The original PHP portal source was observed in the target's Gitea instance; no publicly distributable upstream source repository was verified. Ordinary portal business is reconstructed from public behavior.
- PhpSpreadsheet 3.7.0 is the genuine vulnerable release for CVE-2025-22131. CI #48167363705 verifies a real XLSX package round-trip in which the 3.7.0 HTML writer emits the attacker-controlled sheet title as raw navigation markup; the paired 3.8.0 control verifies that the same class of value is escaped. This proves the writer behavior, not browser-side execution or session theft.
- The original Gitea version is not established by reviewed public sources. Gitea 1.22.1 is an explicit implementation pin, not a claim about the original host.
- `safeapache2ctl` is target-specific C code. The original binary/source is not publicly available; this implementation is a behavior-level reconstruction, not the original binary.
- The review worker uses real Chromium sessions. It must not read or inject Flags.

## Current verification

- Docker build, vulnerable/patched XLSX controls, MySQL/Gitea startup, all-PHP/all-Python syntax checks, C compilation with warnings-as-errors, healthcheck, normal business and stored-XSS browser execution: passed in [CI #48171757711](https://github.com/10010100111000/AttackBoxModule/actions/runs/48171757711). The overall run remains failed at the Root player assertion.
- Composer explicitly declares `psr/simple-cache ^3.0`; the final runtime image autoloads `Psr\\SimpleCache\\CacheInterface`. The 3.7.0 vulnerable XLSX behavior control, 3.8.0 patched control, student/lecturer/admin business smoke, XLSX upload/HTML preview, private Gitea API access, role boundaries and real Chromium notice approval all pass in CI #48167363705.
- Manifest/seed/ACL checks for all seven candidate Flags: passed. The utility dispatcher runs as mark when invoked through jamil's sudo rule, and mark has only the intended safeapache2ctl sudo rule. These checks do not prove that the player can retrieve all seven through the intended attack chain.
- Runtime image: 962,990,166 bytes uncompressed; steady-state target memory 579.6 MiB and 121 PIDs under the 2 GiB CI limit in CI #48167363705. Further size reduction remains desirable before release.
- Exact Jamil User Flag retrieval over real OpenSSH now passes. Stored-XSS browser execution/session theft, CSRF account creation, PHP Filter Chain execution and the web-identity Flag remain pending. A new independent SSH player test for the Python import pivot and Apache module path was attempted in [CI #48168379394](https://github.com/10010100111000/AttackBoxModule/actions/runs/48168379394), but its Mark Flag assertion failed; the Root-stage test was therefore not reached. Do not treat the separate Docker-based privilege-boundary smoke as player-side proof.
- Committed Composer lock and patched PhpSpreadsheet 3.8.0 control: passed. Challenge/Quiz creation, master writeup and writeup mapping: pending.
- No PR has been created. Do not merge or publish until the remaining player paths, Flag/Challenge consistency, final-image acceptance and main synchronization pass on the final commit.
