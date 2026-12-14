# API / Access Control Lab — source research and candidate decision

**Date:** 2026-11-27  
**Status:** research only; no runtime code or challenge files changed.

## Decision summary

Recommend **VAmPI (erev0s/VAmPI)** as the first lightweight API / Access Control Lab candidate. Keep **OWASP crAPI** as a later, broader API capstone/reference, not the first implementation.

Why VAmPI first:
- It is an existing open-source Flask + Connexion REST API with a published OpenAPI 3 document and Swagger UI; it is not a scenario invented for trytopwn.
- The upstream repository provides the vulnerable application code, Dockerfile, OpenAPI spec and Postman collection.
- The author published a detailed article identifying the exact source functions responsible for BOLA, mass assignment, unauthorized password change, excessive data exposure and SQL injection.
- It is a single application container with SQLite, so it better matches the current one-target-container / Worker lifecycle model and small-resource preference.
- The application is API-first; Swagger UI is the native discovery interface. A separate custom frontend is not required.

Pinned source reviewed:
- Repository: https://github.com/erev0s/VAmPI
- Reviewed commit: \`f16052dce83f05847133ec98f01c5193a41de7d8\` (2026-04-07)
- License: MIT (confirm and retain upstream notices when vendoring).
- Upstream Dockerfile uses a Python 3.11 Alpine builder/runtime multi-stage layout.
- Runtime dependencies in \`requirements.txt\`: Connexion 2.14.2, Flask 2.2.2, Flask-SQLAlchemy 3.0.3, SQLAlchemy 2.0.2, PyJWT 2.6.0, jsonschema 4.17.3 and Swagger UI bundle.


## Stronger production-application candidate: Open WebUI (CVE-2026-45398)

After the initial VAmPI pass, a stronger match for the requirement "real open-source application + real vulnerability + public writeup" was identified: **Open WebUI**, a self-hosted application with an actual published BOLA/IDOR advisory.

### Primary source and exact vulnerable version

- Project: https://github.com/open-webui/open-webui
- Security advisory: https://github.com/open-webui/open-webui/security/advisories/GHSA-4g37-7p2c-38r9
- Tenable research advisory and proof of concept: https://www.tenable.com/security/research/tra-2026-39
- CVE: CVE-2026-45398; GHSA-4g37-7p2c-38r9; CWE-639.
- Affected versions per advisory: <= 0.9.4; patched version: >= 0.9.5.
- Exact reproduction commit identified by the reporter: 4d058a125b17eb57212af5eab98d683548d546e3, version 0.8.11 (2026-03-25). Use this immutable commit as the initial source pin rather than relying only on a version label.
- Advisory severity: CVSS 7.5 High.

### Verified source-level root cause

At the vulnerable commit, backend/open_webui/routers/retrieval.py::_validate_collection_access():
- immediately returns for admins;
- checks user-memory-* collection names against the current user;
- checks file-* collection names through has_access_to_file();
- has no final else branch for knowledge-base UUID collection names.

Knowledge base vector collections use the knowledge base UUID as their collection name. A UUID does not match either guarded prefix, so the check lets it pass. The retrieval endpoints then query the vector DB using that collection name.

The affected API surface is documented by the vendor advisory:

**Read**
- POST /api/v1/retrieval/query/doc
- POST /api/v1/retrieval/query/collection

**Write**
- POST /api/v1/retrieval/process/text
- POST /api/v1/retrieval/process/file
- POST /api/v1/retrieval/process/files/batch
- POST /api/v1/retrieval/process/web
- POST /api/v1/retrieval/process/youtube

The write paths allow a non-owner to append content to another user's knowledge base or, through the web/youtube handler with overwrite=true by default, replace its contents. The advisory also documents the legitimate knowledge API denying access to the same private KB, while the retrieval API permits it. This gives a strong control-vs-exploit comparison for a learner.

### Natural discovery path and writeup evidence

The Tenable advisory documents how a target KB UUID can become known through normal app behavior, including shared model metadata, browser URLs, shared chats and stale group access. This is preferable to handing the UUID to the learner or inventing a hidden parameter.

The advisory includes request/response proof for:
- a control request to GET /api/v1/knowledge/{victim_kb_uuid} that is denied;
- a retrieval query against the same UUID that returns private chunks;
- text/file injection into the same victim collection;
- web/youtube processing that can overwrite the collection.

The PoC is attached to the GitHub advisory and Tenable report. This is a real bug in a production open-source application, not a training-only fake route.

### Runtime fit

Open WebUI's official deployment documentation describes the default single-instance Docker deployment as self-contained:
- embedded SQLite for application data;
- embedded ChromaDB (also backed by SQLite) for vector storage;
- local file storage;
- one Uvicorn worker;
- no external database or Redis required for a single instance.

That is compatible with the existing one-target-container model. However, this is not a tiny image:
- the official slim image is documented at about 197 MB compressed but omits local embedding and document-processing runtimes;
- the full image is documented at about 1.62 GB compressed;
- the default local all-MiniLM-L6-v2 embedding runtime uses roughly 500 MB RAM per replica.

Therefore the actual target image and runtime memory must be measured before approving this as the first API Lab. Do not silently replace the real embedding/vector path with a fake implementation. A possible optimization is to build from the pinned upstream Dockerfile with the smallest supported real embedding setup, but this requires a prototype and measurement.

Official runtime references:
- https://docs.openwebui.com/getting-started/advanced-topics/scaling/
- https://docs.openwebui.com/getting-started/quick-start/

### Proposed Challenge design for Open WebUI

One Open WebUI Lab; all Challenge documents use lab: open-webui and separate folders/slugs. No cross-Challenge auto-unlock.

Possible structure:
1. **Private Index** — read another user's private knowledge base through the retrieval query endpoint. Primary objective: confidentiality/BOLA.
2. **Shared Ink** — append attacker-controlled content to another user's knowledge base through the text/file processing endpoint. Primary objective: unauthorized write / integrity.
3. **Blank Slate** — replace a victim knowledge base through the web/youtube processing handler's overwrite behavior. Primary objective: destructive authorization bypass.

These are stages of the same underlying collection-authorization failure, so a cumulative model is reasonable: 1 Flag, 2 Flags, 3 Flags. However, do not finalize Flag placement until the exact app seed and API response behavior are prototyped. The lab can use generated content/knowledge records and random versioned Flags, but the learner must retrieve/verify them through the actual upstream endpoints. Avoid adding a fake endpoint solely to reveal a Flag.

The UUID discovery itself should remain part of the exercise: seed a private knowledge base, create a legitimate shared model/chat or other normal UI artifact that exposes its stable identifier, then revoke access or use a second user to reproduce the retrieval-layer gap. This matches the advisory's real prerequisite.

### Candidate decision update

For a production-application API Access Control Lab, Open WebUI is now the **preferred research candidate** because it has:
- a real maintained open-source application;
- an exact vulnerable source commit;
- a published CVE/GHSA and Tenable writeup;
- a documented read-vs-write authorization gap across multiple real API endpoints;
- a default single-container deployment model.

VAmPI remains the **lightweight fallback** if Open WebUI's image/model footprint proves too large. VAmPI is a real open-source API project with exact source-level BOLA, mass assignment and unauthorized password-change bugs plus the author's detailed writeup, but it is purpose-built as a vulnerable API rather than a normal production application.

OWASP crAPI remains a later reference: it has rich official BOLA/BFLA/mass-assignment challenges and solutions, but its minimal Compose configuration documents roughly 800 MB minimum reservations, around 2 CPUs and multi-service deployment.

## Candidate comparison

| Candidate | Source and learning evidence | Runtime fit | Decision |
| --- | --- | --- | --- |
| VAmPI | Upstream source, OpenAPI 3, Swagger UI, author vulnerability analysis and independent walkthrough | One Flask API container + SQLite; small and simple | **First candidate** |
| OWASP crAPI | OWASP project; official challenge list and challenge solutions cover BOLA, BFLA, mass assignment, JWT, SSRF and business flows | Microservices; minimal compose documents ~800 MB reservations, ~3.2 GB limits and around 2 CPUs | Later advanced reference; too heavy for first single-target Lab |

crAPI references:
- https://github.com/OWASP/crAPI
- https://owasp.github.io/www-project-crapi/
- https://github.com/OWASP/crAPI/blob/develop/docs/challenges.md
- https://github.com/OWASP/crAPI/blob/develop/docs/challengeSolutions.md
- https://github.com/OWASP/crAPI/blob/develop/deploy/docker/docker-compose.minimal.yml

VAmPI references and walkthroughs:
- https://github.com/erev0s/VAmPI
- https://erev0s.com/blog/vampi-vulnerable-api-security-testing/
- https://zerodayhacker.com/vampi-walkthrough/
- https://github.com/erev0s/VAmPI/blob/master/openapi_specs/openapi3.yml

## Verified real vulnerability locations in VAmPI source

These are source-level findings from the pinned upstream code, not proposed fake routes.

### 1. BOLA — cross-user book secret

- File: \`api_views/books.py\`
- Function: \`get_by_title(book_title)\`
- Vulnerable query: \`Book.query.filter_by(book_title=str(book_title)).first()\`
- The vulnerable branch does not scope the book lookup to the authenticated user. The non-vulnerable branch includes \`user=user\`.
- A valid Bearer token is required, but another user's book secret can be read by title.
- This is a clean API1/BOLA objective with a natural data object and secret field.

### 2. Mass assignment — self-register as administrator

- File: \`api_views/users.py\`
- Function: \`register_user()\`
- The OpenAPI registration schema only declares username, password and email.
- The implementation nevertheless accepts an extra \`admin\` property when \`vuln=1\`, and uses it to set the new account's administrator boolean.
- The behavior can be observed through the genuine \`/me\` endpoint, which returns the authenticated account's \`admin\` property.
- This is a distinct API3/Broken Object Property Level Authorization / mass-assignment learning objective.

### 3. Unauthorized password change — cross-user object authorization

- File: \`api_views/users.py\`
- Function: \`update_password(username)\`
- A valid Bearer token is checked, but the vulnerable branch selects the account using the URL's \`username\` parameter rather than the authenticated token subject.
- The secure branch selects the user from \`resp['sub']\`.
- This is a second independent cross-user authorization failure and can be validated by changing a second test account's password, then authenticating as that account.

### 4. Excessive data exposure / unauthenticated debug endpoint

- File: \`api_views/users.py\`
- Function: \`debug()\`
- Returns \`User.get_all_users_debug()\`, including username, password and admin fields, without an authentication check.
- The route is explicitly present in the OpenAPI spec; the author notes it could be removed from the spec for discovery practice.
- This is a separate information-disclosure challenge, not a prerequisite for the three access-control objectives.

### 5. Additional candidates (not in first scope)

- SQL injection: \`models/user_model.py::User.get_user()\` uses string interpolation into a SQLAlchemy text query.
- User/password enumeration: \`api_views/users.py::login_user()\` returns different messages for unknown username and incorrect password.
- Weak JWT signing secret: \`config.py\` sets \`SECRET_KEY = 'random'\`; \`models/user_model.py\` signs HS256 tokens using this value.
- Regex denial of service and missing rate limits are documented by the upstream author, but should not be included in the initial Lab because they create unnecessary availability/resource risk.

## Proposed Challenge layout

One VAmPI Lab, multiple independent Challenge folders, all bound to \`lab: vampi\`. Do not add cross-Challenge auto-unlock. Do not force unrelated objectives into a cumulative chain.

| Proposed display name | Main objective | Upstream mechanism | Relationship |
| --- | --- | --- | --- |
| Quiet Shelf | Read another user's book secret | BOLA in \`get_by_title\` | Independent |
| Paper Crown | Register an account with an elevated role and verify the role | Mass assignment in \`register_user\` | Independent |
| Borrowed Identity | Change a different account's password using the authenticated API session | \`update_password\` uses path username instead of token subject | Independent |
| Debug Drawer | Discover the debug response exposing all account properties | Unauthenticated \`debug()\` | Independent |

A later integrated assessment can be considered only if there is a genuine workflow joining these objectives. Do not create an artificial dependency simply to increase Flag count.

Flag design should follow the already-approved CI versioning convention:
- short random \`TTP{16-lowercase-base32}\` values;
- generated once per Lab release version and reused for repeat builds of that version;
- injected into real application data fields that are already returned by the vulnerable behavior;
- Challenge Markdown answers generated from the same version manifest;
- no Worker-side Flag generation or grading.

Potential natural Flag placement needs one design pass before implementation:
- Quiet Shelf: store Flag in a seeded victim-owned book's existing \`secret_content\` field.
- Paper Crown: store a Flag in an existing admin-only business object or use a question checkpoint for the \`admin=true\` observation if the upstream app has no natural privileged data response. Do not invent an unrelated endpoint just to expose a Flag.
- Borrowed Identity: place a Flag in a victim account's existing protected book secret or account data and make the unauthorized password change the necessary access step; validate the path end-to-end.
- Debug Drawer: use a seeded account field returned by the real debug response, if this is selected as a Challenge.

## Important implementation cautions

1. **Do not blindly copy the latest upstream branch.** Pin the reviewed commit and inspect the complete dependency graph and license before vendoring.
2. **The upstream app has debug mode enabled** in \`app.py\` (\`vuln_app.run(..., debug=True)\`). Decide whether to disable only the interactive debugger in the training wrapper while retaining the documented API flaws; never expose Flask's interactive debugger to a shared/public network.
3. The app uses a fixed weak JWT secret \`random\`, stores plaintext passwords, and has a database initialization route \`/createdb\` that drops and recreates tables. These are upstream behaviors. Keep the target isolated; do not make \`/createdb\` part of normal player workflow.
4. The API is pure REST with Swagger UI, not a rich consumer-facing website. This is appropriate for an API-specialist Lab; do not spend time inventing a fake storefront frontend.
5. Preserve upstream vulnerable functions. Any changes should be limited to deterministic seed data, generated Flags, safe startup/health handling, and disabling dangerous debug tooling where it is not part of the intended objective.
6. Do not add DoS, RegexDOS or brute-force exercises to the first release.
7. Validate each Challenge over HTTP using two real accounts. Use the upstream API behavior; no fake endpoints or simulated authorization logic.

## Candidate research and feasibility comparison — 2026-11-30

### User direction

Prioritize meaningful Web curriculum gaps first, while maximizing useful training content per target image. Do not force a strict OSCP template, a fixed number of vulnerabilities, or a fixed number of Flags. Existing HTB/OffSec-style machines are welcome; compatible real components may also be combined into an honestly described TryToPwn composite.

A single Lab may contain several real Web entry points, multiple services, credential discovery, a foothold, local enumeration, pivoting and one or more privilege-escalation routes. Challenge and Flag organization follows the actual learning objectives. Do not split near-identical impacts of one vulnerability into artificial separate Challenges.

Current main status: 30/30 Labs pass current independent-attacker E2E; 21 selected scenario variants remain planned in catalog/web-curriculum.json. No new candidate is approved or implemented.

### Camaleon CMS — deprioritized

Do not proceed with Camaleon as the next Lab. The user is concerned about Rails/Gem/ImageMagick and MinIO footprint and the lack of one complete, trustworthy reference for the proposed multi-CVE chain. The number of advisory IDs does not justify the likely maintenance/build cost. Revisit only if a later measured prototype and reliable end-to-end reference materially change this assessment.

### Candidate comparison

No final image sizes or memory measurements have been produced for these candidates. Relative footprint labels are estimates from the required services, not measured results.

| Candidate | Web coverage and learning value | Full path | Likely stack burden | Reference quality |
|---|---|---|---|---|
| **HTB Race** | Grav CMS, phpSysInfo discovery, backup disclosure, password-reset flow, Twig SSTI | www-data → SSH max → filesystem TOCTOU/FIFO root | Low–medium; PHP/Apache, Grav flat files, phpSysInfo, SSH, cron; no DB or browser | Excellent: detailed 0xdf writeup with exact Grav version and source snippets |
| **HTB Environment** | Laravel debug disclosure, environment manipulation/auth bypass, profile-image upload to PHP execution | www-data → GPG vault → SSH user → BASH_ENV root | Low–medium; PHP/Laravel, Nginx, SQLite, SSH, GPG | Excellent: IppSec video and detailed writeups; one upload-CVE attribution conflict needs resolution |
| **HTB Browsed** | Real Chrome extension upload/execution, browser context, internal-service SSRF, Gitea source discovery, Bash arithmetic injection | user larry → writable Python bytecode cache → root | Medium–high; Chromium/Chrome for Testing, Gitea, Flask, Nginx, SSH, Python | Excellent: detailed 0xdf writeup, IppSec video, independent writeups |
| **HTB Code** | Python-in-browser execution sandbox bypass; app source and SQLite discovery | DB password hash → user martin → backup path traversal → root | Low; Flask/Gunicorn, SQLite, SSH, backup utility | Excellent: detailed 0xdf writeup |
| **HTB Interpreter** | Mirth Connect XML/XStream deserialization RCE | mirth → DB/config credential discovery → sedric → local Flask/Python expression injection → root | High; Java/Mirth, database, Flask, SSH | Good: multiple detailed writeups and CVE references |
| **BoidCMS** | Authenticated upload, path traversal/template inclusion, PHP RCE | No verified Linux user/root continuation | Low; PHP flat-file CMS | Good for a Web-only supplement, not a full-machine chain |
| Connected | FreePBX SQLi/database manipulation to RCE | asterisk → incron root | Very high; FreePBX/Asterisk/DB | Good, but SQLi is already well represented |
| Cobblestone | Second-order SQLi, file read, stored XSS, Twig SSTI | SSH → Cobbler XML-RPC root | High / multi-service; advanced difficulty | Good, but defer for later advanced capstone |

### 1. HTB Race — strong low-footprint candidate

**Pinned observations from the public writeup**
- HTB Linux Hard; released 2025-09-02.
- Exposed services: Apache HTTP and OpenSSH on Ubuntu 22.04.5.
- Grav CMS version is explicitly confirmed as **1.7.43** from the exported CMS backup (system/defines.php).
- Grav is file-backed: account data lives under user/accounts/*.yaml; the writeup does not require an application database.
- phpSysInfo is protected by HTTP Basic Auth using the documented default admin:admin; its process list reveals the backup cron credential.
- The restricted Grav backup account can export the full site, exposing the file-backed account store and a higher-privileged user's reset token.
- Authenticated editor-level page editing with Twig processing reaches **CVE-2024-28116**, giving a www-data foothold. The same writeup demonstrates an alternate malicious-theme/proxy route.
- A script comment reveals credentials for SSH user max.
- Root is obtained through a genuine race in a root cron runner: it hashes a group-writable script and executes it after the check; a FIFO/named-pipe synchronization technique controls the timing.

**CVE/version correction**
- Grav 1.7.43 is within the official affected range for CVE-2024-28116 (affected through 1.7.44; fixed 1.7.45).
- Do not attribute CVE-2024-27923 to Grav 1.7.43; it was already fixed in 1.7.43.
- The filesystem TOCTOU/FIFO root path is a local OS race, **not** the planned Web business-state race (race-state-limit). Race must not be counted as covering that Web skill.

**Potential Lab shape**
- One target image with Apache/PHP, Grav 1.7.43, phpSysInfo, OpenSSH and cron.
- No MySQL/PostgreSQL, MinIO, browser or external object store required.
- Multiple natural objectives can be presented without splitting every disclosure: Web reconnaissance/Basic Auth and process enumeration; restricted CMS backup and password-reset workflow; SSTI foothold; SSH User; TOCTOU Root.
- One integrated Challenge with stage Flags is likely more coherent than four tiny Challenges. A separate Web-only Challenge is optional only if it teaches an independently useful objective.

**References**
- Complete walkthrough and target service/version evidence: https://0xdf.gitlab.io/2025/09/02/htb-race.html
- Grav CVE advisory, affected through 1.7.44, fixed 1.7.45: https://github.com/getgrav/grav/security/advisories/GHSA-c9gp-64c4-2rrh
- Grav 1.7 requirements: https://learn.getgrav.org/17/basics/requirements

### 2. HTB Environment — strong Web-focused alternative

**Pinned observations from public references**
- HTB Linux Medium; released 2025-05-03.
- Detailed writeup identifies PHP 8.2.28, Laravel **11.30.0**, Nginx 1.22.1 and an SQLite database.
- CVE-2024-52301 applies to Laravel 11 versions before 11.31.0, when PHP register_argc_argv is enabled. The target's preprod branch contains an authentication bypass, making the environment override a real login bypass.
- The management dashboard exposes a profile-image upload route. Public writeups demonstrate a GIF/PHP polyglot and extension-validation bypass leading to a PHP foothold.
- IppSec explicitly identifies CVE-2025-27515 for the upload validation issue. Laravel's official advisory confirms that 11.30.0 is in the affected range (before 11.44.1), but the HTB official synopsis currently calls the upload issue CVE-2024-2154, and another detailed writeup focuses on extension/WAF behavior. **Do not settle the upload CVE attribution until the exact upload validation code and exploit request are matched to the vendor fix.**
- Post-foothold path: exposed GPG material and encrypted vault → SSH user hish → sudo-preserved BASH_ENV → root.
- One public writeup notes user.txt is readable to www-data in its observed image, so a separate User-stage Flag may be obtainable before SSH. Confirm exact ownership/mode in the reconstructed target rather than blindly assuming.

**Potential Lab shape**
- One target image with PHP 8.2, Laravel 11.30.0, Nginx, SQLite, OpenSSH and GPG.
- No need to deploy a full database server if SQLite matches the source behavior.
- Natural stages: verbose error/recon → environment-based authentication bypass → profile upload to PHP execution → .env and GPG discovery → SSH user → BASH_ENV root.
- This has two clearly distinct Web entry mechanisms and a complete host path. It is a strong contender if the upload path is confirmed and the Laravel app can be reproduced without excessive custom code.

**References**
- IppSec video with timestamps for recon, CVE-2024-52301, upload stage, GPG and BASH_ENV: https://www.youtube.com/watch?v=XUEr-CM3Y6Q
- Detailed Environment writeup, Laravel 11.30.0 and SQLite observations: https://4xura.com/writeups-for-ctfs/htb-writeup-environment/
- Independent writeup: https://dasian.github.io/posts/HTB-environment/
- HTB official machine page: https://www.hackthebox.com/machines/environment
- Laravel CVE-2024-52301 advisory: https://github.com/laravel/framework/security/advisories/GHSA-gv7v-rgg6-548h
- Laravel CVE-2025-27515 advisory: https://github.com/laravel/framework/security/advisories/GHSA-78fx-h6xr-vch4

### 3. HTB Browsed — highest browser/SSRF novelty

**Verified path**
- HTB Linux Medium; public 0xdf writeup and IppSec video are available.
- Public Chrome extension upload page executes submitted extensions in a real headless Chrome/Chrome-for-Testing browser.
- Browser debug logs reveal an internal Gitea instance (the writeup identifies Gitea 1.24.5) with source for a localhost-only Flask app.
- A malicious extension uses the browser's context to reach that internal endpoint. Flask passes a path component to a Bash script using -eq; Bash arithmetic evaluation permits command injection.
- Foothold is user larry.
- Root uses a world-writable __pycache__ directory: a sudo-executed Python extension utility imports a trusted .pyc, allowing bytecode poisoning.

**Engineering implication**
- The largest cost driver is the actual browser runtime and profile, not the Flask app. Gitea can use its embedded SQLite database; do not add an external database unless required.
- The existing Headless Lab already uses Debian Bookworm's real Chromium package and has a measured target image of about 326 MB / 278 MiB runtime. This is useful as an engineering reference, but it does **not** prove Browsed can use the same browser build: verify Manifest V3 extension loading, background service workers and the required browser flags against the pinned browser version.
- A single target image can plausibly run Nginx, Gitea, Flask, Chromium and SSH, but service supervision and browser memory need a prototype. It may be the richest new browser/SSRF Lab and should not be discarded purely from a guessed image size.

**References**
- 0xdf detailed writeup: https://0xdf.gitlab.io/2026/03/28/htb-browsed.html
- IppSec video: https://www.youtube.com/watch?v=duyqJWbzQQk
- HTB official page/synopsis: https://www.hackthebox.com/machines/browsed
- Independent writeup: https://d3vn0mi.com/blog/htb-writeup-browsed/

### 4. HTB Code — low-footprint baseline

**Verified path**
- HTB Linux Easy; detailed 0xdf writeup.
- Gunicorn serves a Python code editor on port 5000; SQLite stores users and code.
- Authenticated user uses the real Python execution feature; a keyword/module filter is bypassed to achieve RCE.
- SQLite contains unsalted MD5 password hashes; recovered credential pivots to martin.
- backy.sh wraps a backup utility with path restrictions; traversal allows a backup of /root.

**Why keep it**
- Likely the smallest and simplest candidate: Flask/Gunicorn, SQLite, SSH and a small backup utility.
- Strong for Python execution sandbox boundaries, source/config discovery, database credential extraction and Linux backup-path traversal.
- It is less rich in distinct Web mechanisms than Race/Environment/Browsed. Keep as a lightweight baseline or an easier Lab, not automatically the best next choice.

**References**
- 0xdf detailed writeup: https://0xdf.gitlab.io/2025/08/02/htb-code.html
- Independent writeup: https://blog.bravosec.net/posts/HackTheBox-Writeup-Code/

### 5. HTB Interpreter — valuable but heavier Java option

**Verified path**
- Mirth Connect 4.4.0 is vulnerable to unauthenticated XStream deserialization RCE (CVE-2023-43208; related original issue CVE-2023-37679).
- Foothold as mirth; configuration reveals DB credentials and channel configuration.
- Database credential/hash recovery leads to SSH user sedric.
- A local Flask notification service running as root evaluates user-controlled template/HL7 fields, giving root.

**Why defer**
- Strong deserialization and healthcare integration learning value, but the Java/Mirth runtime is much heavier than the PHP/Python candidates.
- A useful later advanced Lab if image/resource cost is acceptable.

**References**
- 0x00Jeff writeup: https://0x00jeff.github.io/posts/HackTheBox-interpreter-writeup-linux-medium/
- Independent writeup: https://mrking20.github.io/posts/htb-interpreter-machine/
- NHS advisory for Mirth Connect: https://digital.nhs.uk/cyber-alerts/2023/cc-4400
- CVE: https://nvd.nist.gov/vuln/detail/CVE-2023-43208

### Candidate priority after source review

1. **Race and Environment** remain the first pair to compare for a full machine with rich Web discovery and likely manageable stack.
2. **Browsed** is a serious contender, not merely a fallback: it has the strongest distinct browser-extension/SSRF learning value. Its Chromium cost must be measured against the existing Headless image and browser build.
3. **Code** is the low-footprint baseline and an easy candidate to reconstruct.
4. **Interpreter** remains a later Java deserialization option.

No candidate is approved yet. Race's filesystem TOCTOU does not fill the planned Web business-state race skill. Environment's second CVE label remains disputed until source-level confirmation. Browsed's Chrome extension path must be verified with the actual pinned browser. These are explicit research gates, not assumptions.

### Next feasibility work (still research, not implementation)

- For Race: pin Grav 1.7.43 release and composer.lock, inspect required PHP extensions, and prepare the minimum Apache/PHP/SSH/cron service set.
- For Environment: verify Laravel 11.30.0 Composer lock and SQLite setup, compare the actual upload handler to CVE-2025-27515's fix commits, and verify the exact extension/WAF behavior from the writeups.
- For Browsed: prototype real Chromium/Manifest V3 extension loading using the existing Headless Chromium package as a starting point; measure browser idle/peak memory, then add Gitea SQLite and Flask.
- For Code: recover exact Python/Flask/SQLAlchemy requirements from the writeup/source evidence and determine whether all app and backup behavior fits one container.
- Build only app/service prototypes, not publishable target images yet. Record measured compressed image size, runtime memory, PID count and startup time once the prototypes actually exist.
- Map each candidate to the 21 planned scenario variants in catalog/web-curriculum.json; only mark coverage when the corresponding behavior is independently tested.

No target implementation, Challenge, Flag or Worker code is changed by this research review.


### Dependency facts checked against upstream metadata

These are dependency declarations and published artifact sizes, not completed Docker-image measurements.

**Race / Grav 1.7.43**
- The exact upstream composer.json at tag 1.7.43 requires PHP ^7.3.6 or ^8.0.
- Required PHP extensions declared by Grav: json, openssl, curl, zip, dom, libxml and gd. The official Grav 1.7 requirements page also lists mbstring, simplexml and XML support for a smooth installation.
- The base Grav 1.7.43 application does **not** require ImageMagick, a database server, MinIO, Redis or a model runtime. Grav is flat-file and uses GD for image operations.
- This materially lowers the concern that Race might inherit the Camaleon dependency footprint. It still includes Grav's vendor tree, the Admin plugin, phpSysInfo, Apache, SSH and cron; measure the actual image rather than infer from PHP package count.
- Upstream source metadata: https://github.com/getgrav/grav/blob/1.7.43/composer.json
- Official 1.7 requirements: https://learn.getgrav.org/17/basics/requirements

**Environment / Laravel 11.30.0**
- Upstream laravel/framework composer.json at v11.30.0 requires PHP ^8.2, Composer runtime API ^2.2, and a set of Symfony 7, Guzzle, Flysystem, Carbon, Monolog, UUID and other runtime libraries.
- The HTB target writeup identifies SQLite, so no external MariaDB/PostgreSQL service is needed for the observed path.
- This is still only the framework dependency list. The exact HTB app's composer.lock and application-specific dependencies have not been recovered from an authoritative source, so no full app image estimate is available.
- Upstream metadata: https://github.com/laravel/framework/blob/v11.30.0/composer.json

**Browsed / Gitea + Chrome**
- The writeup identifies Gitea 1.24.5. Official Gitea downloads list the Linux amd64 binary at about 107.9 MiB unpacked / 39.0 MiB xz-compressed. Gitea can use embedded SQLite; no external DB is inherently required for this lab.
- Chrome for Testing Linux x64 full Chrome archive is about 191 MB compressed in the checked mirror; chrome-headless-shell is about 120 MB but must not be assumed to support the required extension workflow. Manifest V3 extension loading and service-worker behavior must be tested with the actual selected browser build.
- The existing trytopwn Headless target provides a real Debian Bookworm Chromium baseline: its current Dockerfile installs Debian's chromium package and its README records a measured image of about 325.8 MB and runtime memory about 278 MiB. This is not a measurement of Browsed.
- Gitea artifact index: https://dl.gitea.com/gitea/1.24.5/
- Chrome for Testing artifact size reference: https://mirror.yandex.ru/mirrors/storage.googleapis.com/chrome-for-testing-public/151.0.7911.0/linux64/

### What has not been measured

No candidate target image has been built in this research phase. The Gitea and Chrome numbers above are vendor download artifact sizes; the Headless figures are from an existing different Lab. They must not be presented as final Race, Environment or Browsed image sizes. A proper comparison still requires building the pinned application and its actual vulnerable configuration, then measuring the final target image, idle/peak memory, PIDs and startup.


### Race source pin is now reproducible from upstream Git metadata

The exact Grav 1.7.43 tag is available with both composer.json and composer.lock:
- composer.json blob: cf446dad68eb3dc8dfd26df5c2da4b72069f30b4
- composer.lock blob: 3eac3563b4161ca4f340a9a9fbc12ece0a2f78f8 (231,544 bytes)
- system/defines.php blob: dbce23997ef13a8392c8d355bb1d2d1a43018827; it explicitly defines GRAV_VERSION as 1.7.43 and GRAV_PHP_MIN as 7.3.6.
- composer.json's required PHP extensions include GD, not Imagick; ImageMagick is not a base Grav runtime requirement.
- Grav's own README describes it as a file-based platform with zero installation required.

This confirms that the CMS base can be pinned reproducibly and does not inherently require Camaleon-like ImageMagick or a database stack. It does not yet establish the exact size of a full Grav release ZIP, the additional Grav Admin plugin footprint, or the final Race target image. Those still require an actual pinned build.


### Race follow-up: original reference and exact Grav source pin

The 0xdf Race writeup provides a particularly strong reconstruction reference. It explicitly documents:
- phpSysInfo protected by Basic Auth with admin:admin; the process tree exposes the backup cron command and credential.
- Grav admin under /racers/admin; the leaked credential authenticates as the restricted backup CMS account.
- The backup feature exports the full Grav tree, including user/accounts/*.yaml.
- The exported system/defines.php confirms Grav 1.7.43.
- The account YAML contains password hashes, role/access configuration and reset-token data.
- Editor access enables the documented Twig RCE path; the writeup also includes an alternate malicious-theme path.
- SSH credentials for the next user are found in a backup script comment.
- The root cron runner hashes then executes a path that can be swapped using a FIFO/named pipe.

Reference: https://0xdf.gitlab.io/2025/09/02/htb-race.html

The exact upstream Grav 1.7.43 tag has been pinned:
- composer.json blob: cf446dad68eb3dc8dfd26df5c2da4b72069f30b4
- composer.lock blob: 3eac3563b4161ca4f340a9a9fbc12ece0a2f78f8
- system/defines.php blob: dbce23997ef13a8392c8d355bb1d2d1a43018827

The lockfile is 231,544 bytes of metadata; this is not the installed vendor-tree size. The Grav core package does not include the complete Race CMS state: the exact Admin plugin, theme, phpSysInfo release, site content, user accounts and vulnerable host-side cron scripts still need to be pinned from the reference/source artifacts.

### Race-specific remaining dependency questions

1. Admin plugin: identify the exact 1.x release compatible with Grav 1.7.43 and verify the vulnerable backup/export behavior. Do not install the latest Admin plugin blindly.
2. phpSysInfo: identify a stable tagged release and only include the required PHP modules; the reference confirms the observable default-auth/process-list behavior, but the exact upstream tag is not yet pinned.
3. PHP runtime: build with a PHP 8.x version compatible with Grav 1.7.43's composer lock and Twig sandbox advisory. Do not upgrade Grav or Twig independently; use the exact locked dependency set.
4. Host services: Apache/PHP-FPM, OpenSSH and cron can coexist in one target container with a small init/supervisor. No DB server, MinIO, Redis or browser is required by this path.
5. Data volume: preserve the real exported CMS content and user account YAML, but remove irrelevant docs/tests/cache/build artifacts from the final runtime image. Do not remove files required by GPM/Admin backup or the intended attack path.
6. Root race: reproduce the original root cron runner's actual hash/execute behavior and FIFO timing. Do not replace it with a simplified fake root command.

The next Race feasibility step should be a minimal pinned build with the exact Grav core + Admin plugin + phpSysInfo + Apache/PHP + SSH/cron. Measure the app-only target before adding challenge-specific backup content. This is a prototype measurement task, not a release image.

