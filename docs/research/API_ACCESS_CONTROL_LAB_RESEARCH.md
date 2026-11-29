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

## Revised priority: fill Web coverage first, then maximize Lab density

User direction (2026-11-30): prioritize meaningful gaps in the Web curriculum first, but do not force one vulnerability per machine. Prefer a candidate that naturally covers several currently planned skills in one real application or a coherent composite. If an appropriate full machine already exists, use it; otherwise compose compatible real components and disclose the result as a TryToPwn composite. Linux foothold and privilege escalation are welcome where authentic, but are not mandatory for every Web Lab.

The current structured backlog has 21 planned scenario variants (from `catalog/web-curriculum.json`). Highest-value candidates should be judged against those exact objectives, not just by the number of CVEs.

### Camaleon image-size / deployment risk (must pass before selection)

Camaleon is not a tiny drop-in PHP app. The published Camaleon CMS gem is only about 2.65 MB, but that is not the deployable application size. Its published runtime requirements include Ruby >= 3.0, Rails >= 6.1 and ImageMagick. A real deployment also needs the Rails application, its complete Bundler dependency graph, native libraries, asset/runtime support, and the Facts continuation services (MinIO, OpenSSH and Facter) if we retain the full chain. Facts exposes HTTP, SSH and MinIO as separate network services.

Therefore do **not** estimate the final image from the gem size or commit to Camaleon yet. The likely cost drivers are Rails/Ruby gems, ImageMagick/native dependencies, the CMS assets, MinIO binary/data, and how we package the services. No trustworthy final image-size or memory measurement exists yet.

A useful first prototype should answer only:
1. Build the exact Camaleon 2.9.0 application with a multi-stage Docker build; remove compilers, headers, gem caches and build-only assets from the runtime stage.
2. Measure the app-only image and idle/normal-use memory first, before adding MinIO/SSH/Facter.
3. Add MinIO + SSH + Facter only in a second measured profile, so we can quantify the incremental cost.
4. Test whether MinIO can be kept as a real service in the same target image without a large storage payload; do not bake unnecessary bucket contents or wordlists into the image.
5. Compare the measured result against a simpler candidate before approving the Lab.

If the app-only image is already unreasonably large, or the complete service chain requires too much runtime complexity, drop Camaleon as the next Lab. Do not spend time optimizing a poor candidate just because it has many CVE IDs.

### A smaller composition alternative

If Camaleon fails the size gate, use a genuinely small API/Web application such as VAmPI as a Web-coverage component, then compare whether a separate, authentic lightweight service/privilege-escalation component can be composed around it. This would be explicitly authored as a TryToPwn composite, not presented as an untouched upstream machine. Do not add an arbitrary fake SSH path or artificial sudo rule. The composite only proceeds if the application weakness, foothold and any privesc are all real and technically connected.

### Candidate A — Facts / Camaleon CMS composite (highest research priority)

HTB Facts is a strong base-machine candidate because its public walkthrough describes a complete Linux chain:
- Camaleon CMS 2.9.0 on the Web surface.
- Registration and CVE-2025-2304 mass-assignment role escalation.
- MinIO/S3 credential discovery and an encrypted SSH private key.
- SSH user foothold and sudo `facter` custom-fact privilege escalation.

However, **the commonly cited Facts writeup has a version/CVE inconsistency**: it attributes CVE-2024-46987 to Camaleon CMS 2.9.0, while the official advisory says CVE-2024-46987 was fixed in 2.8.1 (some mirrors say 2.8.2). Therefore 2.9.0 should not be claimed vulnerable to CVE-2024-46987. Do not copy that claim into our Lab.

A more promising approach is to use the exact Camaleon CMS 2.9.0 release and investigate the later advisories whose affected ranges include that version:

| Advisory | Real issue | Reported affected range / fix | Potential teaching value |
|---|---|---|---|
| CVE-2025-2304 | Mass assignment in user update; role escalation | before 2.9.1 | `api-mass-assignment` |
| CVE-2026-120429 | Missing authorization in Admin::MediaController | before 2.9.2 | Media permission bypass, private media access, upload |
| CVE-2026-120430 | Category IDOR in Admin::CategoriesController | before 2.9.2 | `idor` / object-level authorization |
| CVE-2026-102261 | Authorization bypass through `saved_avatar` in media crop | 2.9.0–2.9.2; fixed 2.9.3 | Additional media-object authorization variant; assess overlap with 120429 rather than automatically counting separately |
| CVE-2026-116009 | Media crop URL path traversal / arbitrary file write to ERB view | before 2.9.3 | File-write-to-template-execution foothold |
| CVE-2026-66748 | Authenticated `select_eval` custom-field Ruby expression evaluation | 2.1.1–2.9.1; fixed 2.9.2 | A second, distinct authenticated RCE route |
| CVE-2026-1776 | Path traversal in AWS S3 uploader backend | 2.4.5.0–2.9.1, prior to fix commit | File read if the target is explicitly configured for the AWS S3 uploader |

This creates a potentially rich single-application Web surface on one pinned version (2.9.0), with mass assignment, object authorization, media authorization, path traversal/file write and authenticated code execution. It may also reuse the Facts MinIO/SSH/Facter continuation. **These are candidate paths, not yet verified in a built image.** Verify each advisory's actual source diff, required role/permission, route and configuration on the exact 2.9.0 source before selecting it.

Potential cohesive design:
1. Recon and normal CMS browsing; discover registration, media, categories and custom-field behavior.
2. Use one or more genuinely distinct authorization flaws to reach protected application functionality.
3. Obtain a Web foothold through the real media path traversal or custom-field RCE, if verified.
4. Continue through the actual MinIO/S3 and SSH credential path.
5. Use the original sudo `facter` configuration for the Root stage.

Do not create a separate Challenge for every closely related media authorization bypass. Prefer distinct objectives such as mass assignment, category IDOR, media/file handling, and a real RCE/foothold, with one comprehensive Challenge tying the path together. Multiple stage Flags can be stored in existing application records, files, MinIO objects, and the real user/root locations where appropriate.

Primary evidence:
- Facts attack chain: https://hackpuntes.com/posts/hackthebox/machines/facts-writeup/ and https://sckull.github.io/en/facts/
- CVE-2025-2304: https://nvd.nist.gov/vuln/detail/CVE-2025-2304
- CVE-2024-46987 fixed before 2.9.0: https://github.com/advisories/GHSA-cp65-5m9r-vc2c
- CVE-2026-120429: https://github.com/owen2345/camaleon-cms/pull/1147
- CVE-2026-120430: https://github.com/owen2345/camaleon-cms/pull/1148
- CVE-2026-102261: https://nvd.nist.gov/vuln/detail/CVE-2026-102261
- CVE-2026-116009: https://nvd.nist.gov/vuln/detail/CVE-2026-116009
- CVE-2026-66748: https://github.com/advisories/GHSA-7xm9-634w-f5r7
- CVE-2026-1776: https://github.com/advisories/GHSA-jw5g-f64p-6x78

### Candidate B — Connected / FreePBX

HTB Connected has a coherent real Web-to-root chain:
- FreePBX Endpoint Manager CVE-2025-57819 (unauthenticated database manipulation / SQLi leading to RCE).
- Shell as the Asterisk service account.
- Root-owned incron/service hook path for privilege escalation.

This is a credible full-machine candidate, but it primarily adds another SQLi-to-RCE variant (SQLi already has substantial representation in the existing Labs), and FreePBX is a comparatively heavy/complex telephony stack. Keep it as a full-machine fallback if its build/resource cost is acceptable.

Evidence:
- NVD affected/fixed endpoint versions: https://nvd.nist.gov/vuln/detail/CVE-2025-57819
- HTB Connected path: https://lankylukeaus.github.io/machines/connected.html
- Additional writeup: https://thecyberzilla.com/htb/connected/

### Candidate C — Interpreter / Mirth Connect

HTB Interpreter offers:
- Mirth Connect 4.4.0, vulnerable to CVE-2023-43208 unauthenticated RCE (Java deserialization / patch bypass).
- Configuration and credential discovery after foothold.
- A local Flask service with Python `eval` leading to root.

This is a strong coherent full-machine chain and adds Java deserialization plus Python expression-evaluation behavior. It is less directly aligned with the current 21-item planned backlog, but adds valuable Web-to-host content.

Evidence:
- NVD: https://nvd.nist.gov/vuln/detail/CVE-2023-43208
- NHS England advisory: https://digital.nhs.uk/cyber-alerts/2023/cc-4400
- HTB Interpreter writeup: https://0x00jeff.github.io/posts/HackTheBox-interpreter-writeup-linux-medium/

### Candidate D — Cobblestone (later / advanced)

A rich but Insane-level multi-stage chain:
- Second-order SQLi and MySQL file read.
- Stored XSS.
- Twig SSTI to RCE.
- SSH credential movement.
- Local Cobbler XML-RPC CVE-2024-47533 for root.

This is an excellent example of a coherent composite/advanced Lab, but most techniques overlap skills already represented and the service/dependency footprint is likely higher. Defer until a higher-difficulty slot is needed.

Evidence: https://bitbytelab.io/writeups/htb-cobblestone/

### Current recommendation

**Research Facts/Camaleon CMS first**, because it appears to combine an existing full Linux foothold/root path with several currently relevant Web gaps, especially mass assignment and object-level authorization. The 2.9.0 source is a promising common version for several 2026 advisories, but no candidate is approved until the actual route-level behavior and dependency compatibility are tested.

Keep Connected and Interpreter as alternatives. Keep Open WebUI/LobeHub/Dify as application-only candidates rather than automatically selecting them for the next Lab.

### Required next research checks (no implementation yet)

1. Pin Camaleon CMS 2.9.0 source and inspect the exact fix commits for each candidate advisory.
2. Confirm which findings coexist in that exact source tree and which require the AWS S3 uploader / MinIO configuration.
3. Build a minimal throwaway prototype and measure the actual target image and memory; do not include a local model or unrelated services.
4. Map each selected flaw to a distinct player objective and a Flag only when the real response/business state can expose it.
5. Reproduce the MinIO → SSH → Facter continuation and verify the original Facts path independently of the incorrect CVE-2024-46987 claim.
6. If the Camaleon composite cannot be reproduced cleanly, compare Connected and Interpreter against the planned Web skill gaps before choosing.

No target implementation, Challenge, Flag or Worker code is changed by this research update.
