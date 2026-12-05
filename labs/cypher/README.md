# HTB Cypher

## Scope

- Platform: Hack The Box
- OS: Linux; the reference host is Ubuntu 24.04.2 LTS.
- Difficulty: Medium
- Lab slug: `cypher`
- Status: implementation complete; routine smoke CI and restart checks passed; one-off development chain validation recorded; PR #228 open; manual review pending

## Source and version evidence

The target is the custom Graph ASM application backed by Neo4j. The public reference exposes enough behavior to reconstruct the normal application and the vulnerability chain, but a complete upstream Graph ASM source repository has not yet been verified. The reconstruction must document which application pieces are original-source reuse and which are evidence-based reimplementation.

Observed reference details (0xdf walkthrough, 2025-07-26):

- Nginx 1.24.0 (Ubuntu), OpenSSH 9.6p1 Ubuntu 3ubuntu13.8, Python 3.9.
- Public pages: `/`, `/index`, `/about`, `/login`; `/demo` redirects to login.
- Static assets include Bootstrap, jQuery, VivaGraph and `utils.js`.
- `/testing/` exposes a directory listing and `custom-apoc-extension-1.0-SNAPSHOT.jar`.
- Login is submitted to `POST /api/auth`; the API is a FastAPI application using the Neo4j Python driver.
- The authenticated dashboard has seven query presets: Select All, DNS Names, IP Addresses, HTTP Statuses, TXT Records, MX Records and NS Records.
- The HTTP Statuses query invokes the custom Neo4j procedure `custom.getUrlStatusCode`.
- The public walkthrough identifies BBOT `2.1.0.4939rc` and an unrestricted sudo rule for `/usr/local/bin/bbot`.

Use the reference to preserve actual behavior, not to reproduce broken or accidental 404 links as fake features. The original application has a limited set of core pages; do not invent an elaborate ASM product beyond the observed user journeys.

## Implemented attack-chain design

1. **Cypher login injection:** the login handler interpolates the username into a Cypher query and compares the returned SHA1 value with the submitted password's SHA1. This is the initial unauthenticated access; it does not itself require a Flag.
2. **Custom APOC command injection:** the dashboard's HTTP Statuses query calls `custom.getUrlStatusCode`. The public JAR decompilation shows that the procedure concatenates its URL argument into a `/bin/sh -c` curl command. The resulting shell runs as the `neo4j` service account.
3. **User foothold:** the `neo4j` account's bash history contains the initial database password, which is reused by the `graphasm` Linux account. The User Flag is readable as `graphasm`.
4. **Root:** `graphasm` can run BBOT as root. The reference demonstrates both a limited file-content disclosure via BBOT's whitelist handling and arbitrary Python module loading from a user-writable module directory. Reproduce and test the real BBOT version/configuration behavior; do not substitute a custom sudo script.

TryToPwn does not have to preserve the original HTB two-file Flag layout. The selected design for this Lab is **three Flags**, each marking a meaningful learning checkpoint:
1. **Web Flag:** after the Cypher login bypass, display it directly in a clearly visible, ordinary business card/field on the authenticated Graph ASM Dashboard (for example, the existing Workspace Overview or System Status area). Players must be able to read it on the rendered page without manually discovering or calling an API, inspecting network responses, or reverse-engineering frontend source. The frontend may use its normal backend request internally, but the Flag is a visible UI value, not an API-enumeration task. Do not expose it in public static assets or add a separate Flag-only page/endpoint.
2. **User Flag:** stored in the `graphasm` user's home/normal user-owned location. This checkpoint follows the custom APOC command injection as `neo4j`, Bash History credential discovery and password reuse into `graphasm`. The `neo4j` shell is an important intermediate foothold, but does not need a separate Flag.
3. **Root Flag:** stored in a root-owned location and obtained through the real sudo BBOT privilege-escalation path.

The original public walkthrough explicitly notes that there is no interesting data in the original Neo4j graph, so do not invent a separate Database Flag just to increase the count. Preserve the real Neo4j query functionality and graph model; the Web Flag is a TryToPwn learning checkpoint rendered directly in the authenticated dashboard, not a claim about original HTB data. The player should not need to discover or manually call an API, inspect network responses, or reverse-engineer frontend source to obtain it.

## Flag format and release policy

Every Flag uses the platform prefix and wrapper `TTP{...}`. The text inside the braces may be a short, memorable **L33t / Leetspeak sentence** (preferred for this Lab); it does not have to be random Base32, 16 characters, or a fixed length. Use simple lowercase/number substitutions and underscores between words, for example `TTP{l0g1n_byp4ss_w0rk5}`. Avoid spaces and braces inside the value so it remains easy to copy and submit.

- Keep one release Manifest as the source of truth for all Flag values and locations.
- Give each of the three checkpoints a distinct, meaningful phrase. Do not generate random strings merely for entropy or add extra Flags for intermediate steps that do not need their own checkpoint.
- Rebuilding or restarting the same release must never change a Flag. The Manifest and initialized target data must stay in sync.
- Synchronize every Challenge `quiz.answer` to the exact corresponding Manifest value. Integrated Challenges may reuse earlier values, but must not mint duplicate values for the same checkpoint.
- Flag storage is not restricted to files. For this Lab, render the Web Flag visibly in the authenticated Dashboard UI (not as an API discovery task), use a normal user-owned location for the User Flag, and a root-owned location for the Root Flag.
- The player must obtain each Flag through the intended player-visible path. CI may inspect container state, database rows, permissions and initialization to verify seeding, but that is engineering validation—not proof of player-side retrieval.
- Never print complete Flag values in CI logs. Keep Manifest, initialization data, generator, and Challenge answers in the same PR; validate their consistency on the final PR commit.

## Business functionality acceptance

| Area | Expected behavior | Status |
|---|---|---|
| Public landing page | Graph ASM overview, navigation and graph visualization | PASS; routine business smoke CI |
| About page | Product description and navigation back to the main site | PASS; routine business smoke CI |
| Login | Normal login form, valid/invalid states and Cypher injection behavior | PASS; smoke login plus one-off injection validation |
| Session | Authenticated dashboard gate and logout invalidation | PASS; routine business smoke CI |
| Demo/dashboard | `/demo` requires login; workspace reference is visible in the rendered page | PASS; routine business smoke CI |
| Query presets | Seven observed presets populate the query editor | PASS; smoke UI plus one-off query validation |
| Query execution | Queries execute against real Neo4j and results/errors are rendered | PASS; one-off development validation |
| HTTP status procedure | Real custom Java procedure is registered and called by the HTTP Statuses preset | PASS; registration checked by routine health, command execution one-off |
| Testing directory | Compiled custom procedure JAR is downloadable from `/testing/` | PASS; routine business smoke CI |
| API behavior | Backend routes are used by the UI; query execution requires an authenticated session and no manual API discovery is part of the player path | PASS; one-off development validation |
| Persistence | Neo4j data directory and idempotent seed logic are configured | PASS; restart smoke CI |

A visible control is not accepted merely because it renders. Exercise every important navigation item, form, query preset, API route and state transition. Remove or visibly disable unsupported controls instead of leaving misleading dead links. Preserve legitimate HTTP errors and auth redirects.

## Runtime design

- One Linux Docker target image; no privileged mode, Docker socket, host namespace sharing or container escape.
- Run real Neo4j, the FastAPI application, nginx and OpenSSH in the target. Keep service identities and filesystem boundaries meaningful.
- Use a real Neo4j database and real Cypher statements. Do not replace Neo4j with SQLite, in-memory dictionaries or payload string matching.
- Build and load the real Java custom procedure JAR; do not simulate its output or add a test-only command endpoint.
- Pin BBOT and dependencies to the observed compatible version where feasible; validate the real sudo/module-loading behavior before fixing the image version.
- Persist Neo4j data as required for normal restart behavior; initialize graph data idempotently.

## Implementation snapshot

- Docker target: Ubuntu 24.04, Neo4j Community 5.26.0, Graph ASM FastAPI on Python 3.9.25, OpenSSH, BBOT 2.1.0.4939rc0 on Python 3.12.3, and a linked Java 21 runtime built with `jlink`.
- The dashboard uses a real Neo4j graph and seven working Cypher query presets. The authenticated workspace reference is rendered visibly in the Dashboard HTML; the value is not exposed in public static files or a separate Flag endpoint.
- The custom Java procedure is built as a real Neo4j plugin JAR using JDK 21 `javac --release 21` directly against the pinned Neo4j 5.26.0 libraries, then exposed under `/testing/` for inspection. Its URL-to-shell command construction preserves the intended command-injection mechanism.
- The backend query route is session-protected. This deliberately closes the original unauthenticated query shortcut so the intended player path begins at the public login form and continues through the dashboard UI.
- Three release checkpoints use memorable `TTP{...}` L33t phrases: Web, User and Root. The `neo4j` shell is a foothold, not a separate Flag.
- Routine CI is intentionally smoke-only; it does not exploit the vulnerabilities or traverse the attack chain. A one-off development validation exercised the complete chain once.
- BBOT is pinned to `2.1.0.4939rc0`; its actual sudo/module-loading path is included in player-side acceptance.
- The Neo4j service identity matches the reference host's UID/GID `110:111`.
- The final CI image measured `922123330` bytes (about 879 MiB); the linked Java runtime is about 98 MiB. The CI runtime sample was `724 MiB / 2 GiB` with 82 PIDs.

## Verification record

Routine CI is intentionally limited to engineering and business smoke checks: immutable Flag manifest/seed/Challenge synchronization, image build and startup, health, required Flag-file presence and permissions, published HTTP/SSH listeners, custom Neo4j procedure registration, public pages, normal login/logout, Dashboard graph rendering, visible Web Flag, query-preset UI presence, and a second smoke pass after container restart. It does not exploit the vulnerabilities or run the full attack chain. During development, a one-off player-side validation exercised the complete path once (workflow run `47492181986`): Cypher login injection, all seven Neo4j query presets, real custom Java procedure command execution as `neo4j`, Bash History credential discovery, SSH User Flag retrieval and sudo BBOT custom-module Root Flag retrieval. That one-off run also passed after restarting the container. The final image measured `922123330` bytes (about 879 MiB); the linked Java runtime is about 98 MiB. Routine smoke CI #32 passed on the synced branch, including restart persistence; PR smoke CI #33 also passed. The routine runner runtime sample was `724 MiB / 2 GiB` with 82 PIDs. Container inspection may verify initialization and permissions, but must not be described as player-side exploitation.

## References

- HTB machine: https://www.hackthebox.com/machines/cypher
- 0xdf walkthrough: https://0xdf.gitlab.io/2025/07/26/htb-cypher.html
- IppSec walkthrough: https://www.youtube.com/watch?v=L7Amlj9DKm8
- Neo4j documentation: https://neo4j.com/docs/
- BBOT documentation: https://www.blacklanternsecurity.com/bbot/
