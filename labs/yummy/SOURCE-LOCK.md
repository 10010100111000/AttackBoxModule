# HTB Yummy — Source Lock and Reuse Review

> Research completed before implementation. This file separates observed original-machine evidence from TryToPwn implementation choices. A selected source is not automatically copied into the Lab.

## 1. Original machine evidence

- Official machine: https://www.hackthebox.com/machines/yummy
- Primary walkthrough: https://0xdf.gitlab.io/2025/02/22/htb-yummy.html
- Original platform: HTB Linux / Hard.
- Publicly observed service fingerprint in the 0xdf walkthrough: TCP/22 OpenSSH 9.6p1 Ubuntu 3ubuntu13.5; TCP/80 Caddy. The SSH package fingerprint suggests Ubuntu 24.04; the walkthrough later confirms Ubuntu 24.04.1 from the SSH login banner.
- No official public repository containing the original Yummy application source was found in this source-first pass. The 0xdf article reproduces relevant excerpts of app.py, middleware/verification.py, config/signature.py, the system crontab and scheduled scripts. The full original HTML/CSS/JS source and dependency lockfile are not published there.

### Confirmed Web behavior

- Public restaurant landing page with a table-booking form, contact/subscribe forms and Login/Register/Dashboard links.
- POST /book stores a reservation in MySQL. Authenticated users can register, log in, view their reservations and request an iCalendar reminder.
- GET /reminder/<appointment_id> creates an ICS file in a temporary directory and redirects to /export/<filename>.
- GET /export/<path:filename> joins the user-controlled path to a process-global temporary directory and passes the result to send_file. A player can intercept the redirect and alter the second request path to traverse outside the temporary directory. The directory is removed after the export attempt, so a new reminder/export cycle is needed for repeated reads.
- Important: the original path traversal is in the second /export/<path:filename> request. Do not describe it as a Location-header injection or assume that the initial /reminder route itself accepts a file path.
- /login issues an RS256 JWT in the X-AUTH-Token cookie. verify_token() validates RS256 with the public key. The signing key is generated using a deliberately tiny RSA factor: q = randprime(2**19, 2**20), while the other factor is much larger. The public modulus is exposed in the JWT's jwk.n field. Factoring the modulus recovers the private signing key and allows a valid administrator token.
- /admindashboard concatenates the request's o sort parameter into an SQL ORDER BY clause. The PyMySQL connection enables CLIENT.MULTI_STATEMENTS.
- The MySQL account used by the app has the FILE privilege. The walkthrough identifies secure_file_priv="" as the MySQL setting allowing file export outside the default directory. It also observes the AppArmor service inactive on the original host.

### Confirmed local service chain

- System cron runs /data/scripts/dbmonitor.sh as mysql every minute, table_cleanup.sh as mysql every 15 minutes, and app_backup.sh as www-data every minute.
- /data/scripts is world-writable. The database monitor can execute the newest fixer-v* script when its status-file condition is met. SQL file-write capability therefore leads to execution in the real MySQL service account context.
- Replacing the real backup script in the writable scripts directory leads to execution as www-data on its next scheduled run.
- The QA testing copy of the app contains a Mercurial repository. Its earlier history includes a previous database credential, which is reused for the qa Linux account.
- qa may run a fixed hg pull command as dev; a hook in a caller-controlled destination repository executes in the dev context.
- dev may run a fixed sudo rsync command as root. The wildcard source and rsync ownership options create the final privilege boundary.

The cron schedule is not a web request race condition. It must not be mapped to the Web Academy Race Conditions topic.

## 2. Upstream application and template search

### Original application source

- Search target: public GitHub repositories and public Yummy walkthrough material for the original yummy_db, appointment_email and application source.
- Result: no official upstream application repository or complete source archive was found in this pass.
- Decision: reconstruct the normal Flask business behavior from the published source excerpts and observed routes. Clearly mark this as an evidence-based reconstruction, not a copy of the original source.

### Selected UI source: DinePro

- Repository: https://github.com/techmahr/DinePro
- Pinned commit: 4909c8d507cb3d46ae1f63f66aff2d708c9be7a6.
- The repository's LICENCE file grants MIT terms and identifies Mahroof K as copyright holder. The build preserves the licence and copyright notice alongside the selected assets.
- Relevant assets: responsive Bootstrap restaurant pages, menu, reservation, about, blog and contact layouts; CSS, JavaScript and food/restaurant imagery.
- Scope: use selected HTML/CSS/JS/image assets as a UI starting point only. This is not the original HTB Yummy front end and must not be represented as such.
- Required adaptation before shipping:
  - Rebrand the template and remove template/demo metadata.
  - Keep only navigation links that map to working Lab routes; remove or visibly disable unused links.
  - Give every visible form a real backend action or remove it.
  - The upstream reservation form currently has no meaningful name attributes or backend action; wire it to the real Flask booking route.
  - Vendor required Bootstrap assets locally or remove CDN dependencies. Remove AOS attributes/initialization if AOS is not vendored locally. Do not depend on public CDNs at runtime.
  - Copy only the needed pages and image assets; do not copy the large screenshots/documentation or the entire template repository into the runtime image.
  - Retain the DinePro MIT license and attribution.

### Reviewed but not selected as the application base: restaurant-reservation-web

- Repository: https://github.com/DaniLoBerr/restaurant-reservation-web
- Reviewed on its default branch; no code is copied into the Lab.
- It is a small Flask/Jinja/Bootstrap reservation manager with registration/login, reservation create/read/update/delete and a relational schema. It uses SQLite and a different schema from the original Yummy application.
- Decision: retain as a reference for ordinary reservation workflows only; do not transplant it as the Yummy backend. It uses SQLite and a different users/tables/time-slots/reservations schema, while the Yummy chain requires real MySQL semantics, a FILE-capable account, stacked statements and the original appointment model. It is not the original HTB application.

## 3. Existing AttackBoxModule patterns reviewed

- labs/goodgames: Flask/Jinja application, route-specific templates and pinned upstream UI assets fetched in a build stage. Reuse the source-pin and attribution pattern, not its game UI or SQLite implementation.
- labs/health: one-container Apache/PHP, MariaDB, cron and OpenSSH lifecycle/health-check pattern. Reuse the single-container supervision and service-readiness approach; do not substitute MariaDB for MySQL without proving the SQL/FILE behavior is identical.
- labs/pollution: one-container multi-service layout with MariaDB, Redis, Apache/PHP-FPM, Node and OpenSSH. Reuse only the proven multi-service startup/cleanup pattern.
- No existing Lab currently uses Caddy. Add a separately pinned Caddy binary/package and verify raw path handling through the actual reverse proxy; do not assume Flask-only path tests prove the player-facing route works.

## 4. Implementation pins and boundaries

Observed original versions are limited to the Ubuntu/OpenSSH fingerprint and service identities above. The walkthrough does not disclose exact Caddy, Flask, PyJWT, PyMySQL, ICS, PyCryptodome, cryptography, SymPy or MySQL package versions. Do not claim those versions are original.

Proposed compatibility baseline:
- Ubuntu 24.04 family with current Noble package indexes; the MySQL server and client packages are explicitly version-pinned. Other base packages remain sourced from the Ubuntu 24.04 repositories at build time.
- MySQL 8.0 rather than MariaDB, because the intended chain relies on MySQL CLIENT.MULTI_STATEMENTS, FILE, SELECT ... INTO OUTFILE and secure_file_priv. Ubuntu's 2024-07 security update shipped MySQL 8.0.46 for Noble; this is a historically aligned reconstruction pin, not a confirmed original machine version.
- Flask/PyJWT/PyMySQL/ics/PyCryptodome/cryptography/SymPy pinned in a lock file after the first build and behavior tests.
- Caddy 2.8.4 is copied from the official caddy:2.8.4 container image; its exact original minor version is unknown.
- Real cron, real Mercurial, real OpenSSH, real sudo and real rsync in the same Linux container.

The original source snippets identify the imports and security-relevant behavior but not the complete dependency graph. Any chosen package version must be documented as a reconstruction choice unless independently observed.

## 5. Verified implementation evidence (2026-12-07)

- CI run [#47753282123](https://github.com/10010100111000/AttackBoxModule/actions/runs/47753282123) passed Docker build, container health, normal-business HTTP smoke (including a real ICS download), service/Flag permission boundaries, and an independent player-side Web test.
- The player-side Web test registered and authenticated a customer, booked a reservation, read the Web Flag through the real Caddy/Flask export traversal, read the app and RSA-signature source through the same traversal, factored the live JWT modulus, recovered the RSA signing key, and accessed the administrator dashboard with a forged RS256 token.
- The player-side test also recovers the QA credential from the Mercurial app.py revlog, logs in over SSH, reads the User Flag, runs a benign Mercurial hook as dev, and verifies that dev's sudo rsync rule can place a root-owned probe file in /opt/app. The administrator SQL injection's MySQL FILE write, scheduled fixer execution, www-data cron transition, rsync SetUID preservation, and actual Root Flag retrieval remain explicit release blockers.
- The current CI service/permission checks establish that the MySQL account has a writable scripts directory and that Flag ownership boundaries are correct; they do not substitute for a live SELECT ... INTO OUTFILE and scheduled-execution player-path test.

## 6. Acceptance risks to resolve before claiming fidelity

1. Caddy-to-Flask traversal is verified through the real player-facing route in CI #47753282123; retain this test when changing proxy or route configuration.
2. Verify a real MySQL SELECT ... INTO OUTFILE write as the application DB user to the intended writable scripts directory.
3. Verify MySQL cron execution as mysql, backup execution as www-data, and file ownership/permissions after a clean restart.
4. RSA weak-factor recovery and acceptance of a forged RS256 administrator token are verified against the running app in CI #47753282123.
5. QA SSH, Mercurial hook execution as dev, and the sudo rsync root-owned file-copy primitive are verified in CI #47753282123. Still verify SetUID preservation and actual Root Flag retrieval with the selected rsync package.
6. Keep all target services in one container. Do not require nested virtualization, multiple containers, Docker socket access, host bind mounts, host root or container escape.
7. Separate engineering checks from independent player-side exploitation tests. A seeded Flag or successful docker exec check is not evidence that a player can retrieve it through the intended chain.
