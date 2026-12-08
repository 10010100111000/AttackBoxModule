# OverGraph — Web Coverage Lab Plan

**Status:** full four-Flag player path, normal browser UI regression and restart-persistence checks passed; synchronized with main; ready for one consolidated PR  
**Branch:** active lab development branch  
**Lab slug:** `overgraph`  
**Lab profile:** Linux / Hard  
**Selection date:** 2026-12-08

## 1. Selection rationale

The current Web competency catalog contains 222 fine-grained skills. Only a minority currently have explicit `validated_skills` mappings on Labs whose independent E2E has passed. OverGraph is selected because its connected attack path exercises several weakly covered Web areas in one real application: GraphQL discovery, NoSQL OTP validation, AngularJS client-side template injection, cross-origin CSRF, a JavaScript-URL redirect/XSS chain, and FFmpeg-driven SSRF/local file read.

This Lab must prioritize Web coverage and preserve the source machine's real exploitation continuity. It is not a reason to add unrelated vulnerabilities or force a fixed number of Flags.

## 2. Confirmed exploitation path

This is a behavior-level reconstruction of a Graph Management portal and connected service chain. Player-facing hostnames use TryToPwn-owned `*.trytopwn.test` names. Exact component versions, licenses and source pins are recorded in `labs/overgraph/source-lock.json`.

The confirmed path is:

1. Recon discovers `graph.trytopwn.test`, `internal.graph.trytopwn.test`, and `internal-api.graph.trytopwn.test`.
2. The internal API exposes a real GraphQL API Explorer and introspection schema.
3. Registration verifies an email OTP through a JSON endpoint. The backend's NoSQL query semantics allow an operator object to satisfy the code check, bypassing OTP verification.
4. The AngularJS profile UI renders user-controlled first/last names as client-side templates (CSTI).
5. A public `graph.trytopwn.test` redirect parameter flows through `window.location.replace`; a JavaScript URL loads attacker-controlled script in the public origin.
6. The victim's chat/review browser visits a user-supplied link. The script makes a credentialed cross-origin GraphQL profile update (CSRF), storing a CSTI payload in the victim's profile. When the victim later renders the profile, AngularJS executes it and the script exfiltrates the victim's dynamic `adminToken` from localStorage.
7. The dynamic adminToken is an intermediate authorization credential, not a Flag. It authorizes the real video-upload workflow and the TTP-added Admin Console APIs. The attacker opens the real Admin Console frontend and retrieves a separate, fixed admin-only business-record Flag. The same dynamic credential then authorizes video upload. The backend processes uploaded media with FFmpeg 2.8.4. The source-backed HLS playlist combines the real `concat:` and `subfile` protocols to read `/home/user/.ssh/id_rsa` line by line through a remote playlist response.
8. The SSH key provides the ordinary `user` account. The reference machine's final stage is a localhost-only custom reporting service and a target-specific vulnerable ELF binary, `Nreport`, leading to root through its real memory-corruption/arbitrary-write boundary.

The public sources establish the original behavior; the TryToPwn target remaps the original virtual hosts to `graph.trytopwn.test`, `internal.graph.trytopwn.test` and `internal-api.graph.trytopwn.test`. They do not prove this repository's implementation or E2E. Each stage must be reproduced against the built image.

## 3. Flag design: multiple milestones for continuous exploitation

Use **four distinct, versioned Flags**. They represent real data or privilege boundaries, not one Flag per individual payload. The dynamic `adminToken` is never a Flag and never appears in the release Manifest or Challenge answers:

| Order | Manifest key | Natural target location | Player milestone | Continuity |
|---|---|---|---|---|
| 1 | `account` | Private welcome/onboarding message in the newly registered user's inbox | Complete registration after the real NoSQL OTP bypass and access the authenticated account | Confirms the anonymous-to-authenticated boundary before the more complex browser chain |
| 2 | `admin_console` | A fixed private operations notice / internal admin record stored in the real application database and displayed in the TTP Admin Console frontend | Chain redirect/XSS, CSRF and AngularJS CSTI to obtain the victim's dynamic adminToken; use it to open the real Admin Console and read the private record | The Flag is stable and versioned; the adminToken is only the temporary credential that authorizes the frontend/API |
| 3 | `user` | `/home/user/user.txt` | Use FFmpeg HLS SSRF to read the real SSH private key, authenticate over SSH, and read the User Flag | Requires the admin token from stage 2 |
| 4 | `root` | `/root/root.txt` | Enumerate the localhost-only reporting service, analyze the real `Nreport` binary and exploit its genuine memory-corruption/arbitrary-write boundary | Requires the SSH foothold from stage 3 |

### Flag rules

- The `account` Flag is a documented TryToPwn teaching extension, not a claim about an reference flag. It must be placed in an ordinary private inbox/onboarding record created by the normal successful registration flow. Do not add a special "get flag" endpoint.
- The `admin_console` Flag is a fixed value in a genuine admin-only business record (for example, an internal operations notice) stored in the application's database and rendered by the Admin Console frontend. Seed the record from the release Manifest through the normal database initialization path. The Admin Console must also provide real management functions, not a one-off Flag-only page.
- The reference frontend documents a Graph Management SPA and an `/uploads` page, but does not document a full admin management console. The dedicated Admin Console and its private operations-notice record are explicit TryToPwn teaching extensions, not claims about the reference application. Keep this reconstruction boundary visible in the README and source lock.
- The `adminToken` remains a dynamic, instance-specific authorization credential. The victim browser receives it through the normal login/session bootstrap; the player steals it through the real browser chain and uses it to authenticate to the Admin Console and upload API. Generate/rotate it as a runtime credential according to the instance session lifecycle. Never place it in the Flag Manifest, `quiz.answer`, a fixed fixture, or a Flag comparison. CI validates that different instances can have different adminTokens while the `admin_console` Flag remains identical to the release Manifest.
- The `user` and `root` Flags preserve the source machine's ordinary account boundaries.
- The SSH private key is an intermediate credential, not a fifth Flag. Do not turn arbitrary file contents into artificial Flags merely to inflate the count.
- No Flag is required for GraphQL introspection, the CSTI proof-of-concept, the redirect payload, or the upload itself; those are techniques within the continuous chain.
- All four values are fixed in a versioned Manifest, written to their natural data locations during build/seed, and synchronized with Challenge `quiz.answer` values. Rebuild/restart must not rotate them. The runtime Worker does not generate or inject Flags.

## 4. Progressive Challenge design

Create four cumulative Challenges, all bound to the same `overgraph` Lab:

1. **Account Registration** — complete onboarding and retrieve the private inbox `account` Flag.
2. **Operations Review** — continue from the authenticated account; use the employee workflows to reach the private Operations Review record. This Challenge cumulatively includes the `account` Flag.
3. **Media Processing** — continue from the Operations Review stage, use the media workflow to establish the next account foothold and retrieve the `user` Flag. This Challenge cumulatively includes the first two Flags.
4. **System Integrity** — continue from the previous foothold, investigate the component's privilege boundary and retrieve the `root` Flag. This Challenge cumulatively includes the first three Flags.

The Challenge documents may contain multiple Quiz entries. Repeated references to an earlier Flag must use the same Manifest value and do not count as new independent Flag objectives. Each unique Flag retrieval target receives one independent player-side E2E assertion. A later stage may reuse a verified earlier foothold, but cannot bypass it with preloaded credentials or direct file access.

The first three Challenges and their E2E are the Web-coverage priority. The fourth Challenge preserves the original source machine's Linux privilege-escalation continuity; it must not delay or distort the Web stages. If faithful reconstruction of the custom ELF cannot be supported by source evidence and a real exploit, leave the Root extension unshipped and report the boundary rather than simulating it.

## 5. Skill mapping — only claim what the source and E2E prove

Candidate mappings to verify independently:

| Area | Candidate skill IDs | Evidence required |
|---|---|---|
| GraphQL | `graphql.introspection`, `graphql.idor` | Real Playground/introspection returns the implemented schema; an ordinary authenticated account can query another user's task objects and recover the victim's assigned user ID, while a nonexistent username returns no tasks |
| API discovery | `api_testing.api-recon` | Player discovers the real GraphQL endpoint and related API routes through normal recon |
| NoSQL | `nosql.operator-auth-bypass` | Actual database query/operator behavior bypasses OTP verification; patched/negative control rejects the operator object |
| AngularJS CSTI | `xss.client-template`, `dom_vulnerabilities.client-template` | Real Chromium evaluates the user-controlled profile template in the victim browser |
| Redirect / browser context | `dom_vulnerabilities.open-redirect` | Actual `location.search` → `window.location.replace` flow reaches the JavaScript URL sink |
| CSRF combination | `csrf.xss-combination` | Separate-origin attacker causes a real victim browser to perform the state-changing GraphQL profile update with its session |
| SSRF | `ssrf.basic` | Real FFmpeg processing makes the attacker-controlled HLS request and reaches the intended local-file protocol path |
| File access | `file_read.wrapper-abuse` only if the actual FFmpeg protocol behavior supports this exact classification | Independent player recovers the SSH key through FFmpeg; do not claim generic path traversal/LFI without evidence |

GraphQL IDOR is an intentional, source-backed resolver authorization gap in the `tasks(username)` query: the resolver accepts an arbitrary username without checking object ownership. Validate it with a two-account positive/negative comparison before mapping `graphql.idor`. Do not claim GraphQL batching, GraphQL alias rate-limit bypass, blind SSRF, file-upload parser mismatch, or classic path-traversal skills merely because GraphQL, SSRF and upload exist. Add only skills supported by the observed implementation and independent tests.

## 6. Source-first implementation requirements

### Admin Console teaching extension

- The reference application evidence shows a Graph Management dashboard, Inbox, Profile, Tasks and an `/uploads` page. It does not establish a full admin CRUD/settings console. The original `/uploads` menu is client-side revealed by an `admin` value in localStorage, while the upload API separately checks the dynamic `adminToken` header. Do not mislabel this original upload page as a full admin management portal.
- Reuse the existing Graph Management SPA's public registration/login and authenticated shell. Do not build a second user system, separate frontend application, or duplicate ordinary login flow.
- Add one small **Admin Sign-in** page within that same SPA. It accepts the stolen dynamic `adminToken` as an authentication credential, validates it server-side, and establishes the frontend's admin session. This is a credential-entry screen, not a new account/password database. The token is never a Flag or a stable fixture.
- Add an **Admin Console** route within the same SPA with a working operations overview and database-backed private-notices/reports management. Every visible control must perform a real action. This is a clearly documented TryToPwn teaching extension, not a claim about reference.
- Protect all Admin Console data/actions server-side. A client-side `admin=true` flag may reveal navigation only; it must never grant backend authorization. Invalid, expired, or ordinary-user credentials must be rejected.
- Place the fixed `admin_console` Flag in a realistic private operations notice/report record. During deterministic initialization/acceptance, set that record through the same Admin Sign-in + Admin Console frontend form used by administrators, using the release Manifest value. The database stores the record; the Manifest remains the source of truth for CI comparison. Do not create a `/flag` endpoint, echo the token as a Flag, or put the Flag in the token.
- The E2E player must obtain the Flag by entering the stolen dynamic credential in the frontend Admin Sign-in page, navigating the Admin Console, and reading the rendered business record. Direct database reads or test-only APIs do not count.

- Reconstruct the original public landing page and the internal Graph Management SPA as real navigable applications. Preserve the three-vhost discovery structure and meaningful normal workflows.
- The original internal application is a custom Express/AngularJS application; the published technical reference shows the real GraphQL and NoSQL behavior. Search for original public source/artifacts first. If no distributable source is available, document the reconstruction boundary and implement real application logic rather than static/mocked responses.
- Use a real MongoDB-compatible query engine and preserve the vulnerable OTP query semantics. No string matching or handcrafted response to `$ne`.
- Use the real AngularJS template compiler/runtime in the browser. Do not simulate CSTI by matching a payload string or returning a fake callback.
- Use a real GraphQL parser/schema/resolver stack and a real introspection endpoint.
- The redirect and CSRF path must run in real Chromium with real origins, cookies, browser storage, and cross-origin rules. The victim browser belongs to the Lab itself and must not read or inject Flags.
- Use a real FFmpeg 2.8.4 binary from the official signed source archive. Verify its detached PGP signature against the pinned upstream signing-key fingerprint before compilation, then validate the HLS + `concat:` + `subfile` protocol behavior. The E2E must recover `/home/user/.ssh/id_rsa` line by line through the actual uploaded playlist. Pin its exact version/build and include a patched/negative control where practical. Do not replace FFmpeg with a mock file reader.
- The `Nreport` binary is target-specific. If source is unavailable, reverse-engineer and document the behavior-level reconstruction. Its final exploit must operate against the actual compiled ELF and a real localhost-only service; no privileged container, host access, Docker socket, or container escape.
- Pin every dependency, license, artifact checksum and source URL. Do not assume original exact versions when the source does not establish them.

## 7. Runtime and isolation

One Linux Docker target. Keep only the player-facing HTTP and SSH services exposed; internal API, database, FFmpeg worker, browser review service and custom reporting listener must bind to loopback/private target interfaces as appropriate.

No privileged mode, Docker socket, host mounts, host networking, NET_ADMIN, nested Docker, host compromise, container escape, or Worker deployment. Root means target-container UID 0 only.

Use a multi-stage build, minimal runtime packages, healthcheck, deterministic initialization, and persistent test data only where needed. Measure image size, steady-state memory and PIDs; do not trade genuine vulnerable components for lightweight mocks.

## 8. Acceptance gates

1. Source lock records upstream URL, exact artifact/version/commit, checksum, license, affected range and reconstruction boundary.
2. All visible pages, links, account flows, inbox, profile, upload and normal admin workflows work; no dead visible controls or accidental 404/500.
3. Real NoSQL OTP bypass passes from an independent unauthenticated attacker; ordinary invalid OTP and patched/negative control fail.
4. Real GraphQL API Explorer/introspection works. An independent normal user can query the victim's task object while the same query for a nonexistent username returns no objects; verify the cross-account resolver authorization gap with two accounts.
5. Real Chromium proves the redirect/XSS → CSRF → AngularJS CSTI → victim dynamic adminToken theft chain. A normal browser negative control must not leak the credential.
6. The same SPA contains a working Admin Sign-in screen and Admin Console. The sign-in screen accepts the stolen dynamic adminToken as a credential; protected APIs validate it server-side. The Admin Console has real database-backed management functions. The player uses the stolen credential in the frontend to retrieve the fixed `admin_console` record Flag; the submitted answer must equal the release Manifest value, never the token.
7. Prove the dynamic adminToken is not fixed across independent instances or restarts where the documented lifecycle rotates it, while the `admin_console` Flag remains fixed across rebuild/restart for the same release. Invalid or expired credentials must be rejected.
8. The stolen adminToken is accepted by the real upload endpoint; invalid tokens are rejected.
9. Real FFmpeg processes the uploaded HLS playlist, performs the actual `concat:`/`subfile` requests, and the independent attacker reconstructs the SSH private key through the remote playlist callback; direct player access to that key is denied.
10. SSH access uses the recovered key and retrieves the exact User Flag.
11. If the Root extension is retained, the independent player tunnels to the real localhost reporting service, exploits the actual ELF, proves target UID 0, and retrieves the exact Root Flag.
12. Every unique Flag matches the release Manifest, initialized DB/file data and all referencing Challenge `quiz.answer` values. The dynamic adminToken is explicitly excluded from this comparison. Rebuild/restart persistence is verified.
13. Each Flag has a separate independent player-side assertion; later stages may reuse earlier verified footholds. No `docker exec`, DB direct reads or filesystem mounts may count as player retrieval.
14. Update `catalog/web-competencies.json` and `catalog/web-curriculum.json` only with skills actually proven by final E2E.
15. Run build/start/health, normal business, browser, security/isolation, Flag consistency, writeup consistency and final PR-head regression checks.
16. Synchronize the branch with latest `main`; submit one consolidated PR only after the complete scope is tested.

## 9. Verified implementation status

The independent non-root player path passed all four versioned Flags on code commit 1ba2685e8ba78de3f7b110fea916fd4cc77953de (CI run 48140395009). The run built the target and attacker images, started one isolated target, passed the real browser and FFmpeg stages, authenticated over SSH, proved target-container UID 0 through Nreport, and compared all four answers with release 0.1.0. The measured target image was 420,205,121 bytes; steady-state memory was 367.3 MiB with 198 PIDs. The account-lock correction sets an unguessable shadow password hash while SSH password authentication remains disabled.

The expanded post-main-sync acceptance pass passed on commit b13077546930aa6711f697eebe49d2f0d07bb908 (CI run 48174360253). It includes the independent four-Flag player path, authorization negative controls, normal employee/admin browser regression, independent instance credentials, restart persistence and release/Challenge/Writeup consistency. The target image is 434,039,205 bytes; steady-state memory is 423.2 MiB with 198 PIDs. Main is synchronized; the remaining delivery step is one consolidated PR. Main merge and GHCR publication remain pending.


## 10. Latest review changes

- Profile and Tasks controllers now resolve the authenticated user directly instead of depending on the shell's asynchronous state, preventing direct-route refresh races.
- Challenge metadata is progressive: C1 has the account Flag; C2 includes account + Operations Review; C3 includes the first three; C4 includes all four. Challenge titles and summaries describe business objectives rather than naming hidden implementation components.
- The API UI is documented as the OneGraph API Explorer. It is a custom query interface backed by the real GraphQL.js endpoint, not a third-party GraphQL IDE.
- Expanded Chromium regression is being added for registration request/error handling, API Explorer introspection, public portal navigation, employee login, Profile persistence, Tasks loading, Inbox rendering, administrator sign-in, notice create/delete, Reports, Uploads and Media Management.
- The post-sync full player-path and normal UI regression passed in CI run 48174360253 on commit b13077546930aa6711f697eebe49d2f0d07bb908. Main synchronization commit: 51eaf009455d88a837f81e9d8f4b164b682e99ac. No PR has been created yet; one consolidated PR is the next delivery step. No merge or GHCR publication has occurred.
