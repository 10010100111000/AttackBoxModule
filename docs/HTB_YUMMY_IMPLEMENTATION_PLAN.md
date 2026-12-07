# HTB Yummy — TryToPwn Reconstruction Plan

> Status: implementation in progress on `lab/htb-yummy`; Docker build, health, normal-business/ICS smoke, service/Flag boundaries and player-side Web-to-dev path pass in CI #47753282123. MySQL SQLi/FILE, scheduled MySQL execution, www-data cron transition, rsync SetUID preservation and actual Root Flag retrieval remain pending.
> Source identity: HTB machine `yummy` (Linux, Hard). This is a faithful reconstruction target, not a claim of official HTB source-code redistribution.

## Why this machine

The current verified Web curriculum snapshot (2026-12-06) reports JWT at 0/6 granular skills. Yummy provides a coherent, real application path that exercises authentication-token analysis and forgery, source disclosure, SQL injection in an administrative workflow, and the consequences of database file-write permissions. It also supplies a meaningful Linux continuation without requiring container escape or host access.

Primary sources:
- HTB machine: https://www.hackthebox.com/machines/yummy
- 0xdf detailed write-up (2025-02-22): https://0xdf.gitlab.io/2025/02/22/htb-yummy.html
- Independent corroborating write-up: https://lazyhackers.in/article/htb-yummy
- Source/reuse decision record: [labs/yummy/SOURCE-LOCK.md](../labs/yummy/SOURCE-LOCK.md)

## Evidence-backed original path

1. A restaurant reservation website is served through Caddy; the original target redirects to the `yummy.htb` host.
2. The authenticated reminder flow creates an ICS file and redirects to /export/<filename>. The second /export/<path:filename> request joins the player-controlled path to a process-global temporary directory; intercepting and changing that request enables path traversal and arbitrary file reads. This is not a Location-header injection.
3. The Flask application uses an RS256 JWT cookie. Its key-generation code chooses one RSA prime factor from the tiny 2^19–2^20 range; the public modulus is exposed in the token. Factoring the modulus recovers the signing key and permits a valid administrator token.
4. The administrator reservation listing concatenates its sort/order parameter into SQL. The PyMySQL connection enables CLIENT.MULTI_STATEMENTS; the database account has FILE capability, and secure_file_priv="" plus the observed inactive AppArmor service permit the demonstrated file-write path.
5. A MySQL-scheduled script and a writable scripts directory provide execution as the MySQL service identity; a separate scheduled backup script can be replaced to obtain the web-service identity.
6. Mercurial repository history exposes an earlier credential. A Mercurial hook provides the next local-user transition.
7. A sudo rsync permission permits the final root transition.

Important correction: the cron jobs are scheduled execution primitives. Do **not** map this path to the Web Academy Race Conditions topic or claim that it teaches a web request race condition. It is also not a proof of all JWT attack variants; map only the exact JWT behavior implemented and independently verified.

## Proposed single-container architecture

- One Linux Docker image and one container, consistent with the current Worker contract.
- Caddy as the public HTTP reverse proxy.
- A real Flask application with persistent MySQL-backed restaurant reservations, registration/login, reservation creation, reminder/ICS export, customer dashboard and administrator reservation management. The original source is not public as a complete repository; normal behavior will be reconstructed from published source excerpts and observed routes.
- Oracle MySQL 8.0 as a local service (not MariaDB), with a pinned, documented version and narrowly configured permissions needed for the authentic file-write mechanism.
- Real cron daemon and real scheduled scripts under the application data directory.
- Mercurial repository/history and real sudo rsync configuration for the later Linux stages.
- OpenSSH for the qa and dev user stages; keep all services within this one container.
- No Docker socket, privileged container, host bind mount, container escape, or fake vulnerability endpoint.

All exact component versions and distro package sources remain to be verified before implementation. Do not infer them from the write-up's observed OpenSSH banner alone.

## Normal application requirements

Build a usable restaurant product before finalizing challenges:
- Public landing page, menu/restaurant information, booking form, booking confirmation, and calendar export.
- Registration and login with normal session behavior.
- Customer reservation listing and ordinary account actions.
- Administrator reservation management with search and sort controls.
- Real database-backed create/read/update behavior and sensible validation/error handling.
- Navigation and visible controls must lead to working pages or explicitly disabled states.

The original write-up confirms the reservation, registration/login, calendar export, and administrator reservation flows. Any additional ordinary pages must be documented as reconstruction choices, not asserted to be original HTB content.

## Candidate Challenge / learning objectives

These are provisional until the application and real exploit paths are implemented and tested:

1. **Reservation Export** — discover and verify the calendar export file-read boundary.
2. **Administrator Access** — analyze the JWT implementation and recover the exact signing weakness; demonstrate the resulting authorization boundary.
3. **Reservation Management** — identify the unsafe SQL construction in the sort parameter and establish the actual database capability boundary.
4. **Scheduled Task Execution** — connect database file-write behavior to the real scheduled scripts and service identities.
5. **Local User Access** — recover the historical credential from the Mercurial repository and verify the intended user boundary.
6. **Root Access** — validate the actual sudo rsync behavior and retrieve the root-stage Flag through the player path.

Challenge count and Flag count may change after the real application and stage boundaries are verified. Do not create a Flag for every technical step merely to inflate the catalog.

## Web curriculum mapping

Potential mapping, subject to implementation and scoped verification:
- `jwt.*`: only the exact signature/verification behavior supported by the original source and reconstructed implementation.
- `file_read.path-traversal` / `file_read.absolute-path`: only if both forms are independently reachable and tested.
- `sqli.stacked-query` / `sqli.file-operations`: only if the reconstructed DBMS and SQL execution mode genuinely support the demonstrated behavior.
- `information_disclosure.config-leak` or `information_disclosure.source-maps`: do not use these IDs unless the actual leaked artifact matches the definition; source-code disclosure may require a more precise existing competency or a taxonomy addition.

Do not mark skills as validated from the write-up alone. Update `catalog/web-curriculum.json` only after scoped tests pass. In particular, do not claim Race Conditions coverage for cron scheduling.

## Source-first and implementation gates

1. Source First is complete: inspect the selected DinePro MIT template at pinned commit 4909c8d507cb3d46ae1f63f66aff2d708c9be7a6, the reviewed MIT Flask/SQLite reservation app, and existing GoodGames/Health/Pollution service patterns. Follow the reuse and rejection decisions in labs/yummy/SOURCE-LOCK.md. No existing Lab uses Caddy; add a pinned Caddy build and test path handling through it.
2. Verify source evidence, original behavior, licenses, and exact upstream component versions.
3. Implement the ordinary restaurant workflows and record the route/interaction acceptance table. The current HTTP smoke and permission-boundary checks pass in CI run #47748764010.
4. Implement the real vulnerable mechanisms; no hard-coded responses, fake APIs, test backdoors, or simulated exploit outcomes.
5. Define stable Flag storage and a versioned manifest; keep manifest, initialization data, and Challenge answers synchronized in the PR.
6. The single image builds, passes health, normal-business (including ICS download) and service/permission checks, and the independent player-side Web path passes in CI run #47753282123. The live export traversal reads the Web Flag, application source and RSA-signature source; RSA weak-factor recovery and forged RS256 administrator access are verified. Next gate: MySQL SQLi/FILE, scheduled MySQL execution, www-data cron transition, rsync SetUID preservation and actual Root Flag retrieval. The QA SSH, Mercurial hook-as-dev and root-owned rsync file-copy primitives already pass player-side CI; engineering checks are not exploitation evidence.
7. Generate the Lab write-up from the single stage-ordered master write-up and synchronize Challenge write-ups using the repository scripts.
8. Update curriculum coverage and generated coverage reports only to the extent supported by passing evidence.

## Open questions / risks to resolve

- Exact original Caddy, Flask, PyJWT, PyMySQL, ics, PyCryptodome, cryptography, SymPy and MySQL package versions are not disclosed by the public write-up. Pin tested reconstruction versions and label them as such; do not present them as original versions.
- Reproducible configuration for MySQL FILE writes under AppArmor and secure_file_priv without broadening privileges beyond the demonstrated requirement.
- Cron timing and file ownership behavior under container startup/restart.
- The complete original app source was not found in this source-first pass. Use the selected MIT DinePro front-end assets as a UI starting point only, preserve its license, and reconstruct the Flask business backend from evidence. See SOURCE-LOCK.md for the reviewed but rejected SQLite reservation app.
- Whether the original root-stage rsync behavior can be reproduced faithfully with the selected distro package; do not substitute an unrelated privilege escalation.

## Out of scope

- Reproducing HTB flags, private machine image, or proprietary assets.
- Container/host escape, Docker socket access, multi-host networking, and Worker deployment.
- Claiming web race-condition coverage based on periodic cron execution.
- Treating the original write-up as proof that our Docker reconstruction works.


## Implementation log — 2026-12-07

- Selected branch: `lab/htb-yummy`; the implementation remains isolated from `main`.
- Completed the single-container Ubuntu/MySQL/Caddy/Flask/SSH/Cron reconstruction, the DinePro MIT UI adaptation, four Flag files, and normal restaurant workflows.
- CI #47753282123 passed image build, container health, normal HTTP workflows including a real ICS download, Flag permission boundaries, and the independent player-side path through Web disclosure, RSA JWT administrator forgery, Mercurial credential recovery, QA SSH/User Flag, Mercurial hook execution as dev, and a benign root-owned rsync file copy.
- The Mercurial app.py revlog is configured so the historical QA credential remains visible through the original file-read path.
- Remaining release gates: administrator SQLi/MySQL FILE write, scheduled MySQL fixer execution, www-data cron replacement path, rsync SetUID preservation, actual Root Flag retrieval, Challenge/Writeup synchronization, and final main-branch sync.
- The selected DinePro upstream MIT licence and copyright notice are preserved in the image and documented in SOURCE-LOCK.md.
- At the time of this initial implementation log, no PR or completed Root Flag E2E was claimed; this historical status is superseded by the completion update below.


## Completion update — 2026-12-08

- The four-Flag independent player path is complete: authenticated calendar-export traversal and source disclosure, RSA factorization and RS256 administrator token forgery, administrator SQL injection with MySQL FILE writes, mysql scheduled fixer execution, www-data backup execution, Mercurial credential recovery, QA SSH, the QA-to-dev Mercurial hook, sudo rsync SetUID preservation, and exact Root Flag retrieval.
- Normal restaurant workflows, ICS download, service startup/health, MySQL FILE capability, service identities and permission boundaries passed.
- Challenge `challenges/yummy/Yummy.md` contains the four cumulative Flag objectives. `challenges/yummy/writeup.md` is generated from the stage-ordered master writeup and is checked by the repository writeup-sync workflow.
- Curriculum machine record, machine research queue, Lab inventory and generated Lab-to-skill report are synchronized with the latest main snapshot.
- Final push validation passed: [Yummy CI #47881043703](https://github.com/10010100111000/AttackBoxModule/actions/runs/47881043703). Final PR-head validation also passed: [Yummy PR CI #47884892789](https://github.com/10010100111000/AttackBoxModule/actions/runs/47884892789).
- Complete implementation was submitted in [PR #251](https://github.com/10010100111000/AttackBoxModule/pull/251) and merged into main as `6bd7c9c2e57aa0845b6a4d876943b7c2453c4104`. All 15 PR-wide regression workflows passed on the final PR head, including Yummy, curriculum, writeup consistency, image build validation and existing-Lab E2E checks.
- Main-branch publication passed in [CI #47885665334](https://github.com/10010100111000/AttackBoxModule/actions/runs/47885665334). Published `ghcr.io/10010100111000/attackbox-labs:yummy-latest` and immutable `ghcr.io/10010100111000/attackbox-labs:yummy-sha-6bd7c9c2e57a`; digest `sha256:3e46261746858ccd64a205a0e2740be3414f669ac88a318d341ff968b85f8914`.
