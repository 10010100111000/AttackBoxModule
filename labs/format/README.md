# HTB Format — Lab implementation plan

> Status: preparation / source verification in progress. This is an internal engineering README, not player-facing Challenge text.

## Scope

- Source machine: Hack The Box **Format** (Linux, Medium; released 2023-05-13).
- Lab slug: `format`.
- Working branch: `lab/htb-format`.
- Target contract: one Linux amd64 Docker image and one target container, with multiple real processes/services where required.
- Intended outcome: reproduce the original machine's meaningful Web-to-Root chain, not a Web-only micro-lab. Web, User and Root Challenges may share this target, but each Challenge must independently start from the platform-provided clean target state.
- No PR is created by this preparation step. Do not merge to `main`.

## Primary references

1. HTB machine page: https://www.hackthebox.com/machines/format
2. 0xdf detailed writeup (primary implementation reference): https://0xdf.gitlab.io/2023/09/30/htb-format.html
3. Independent walkthrough: https://fluff.me/posts/writeups/htb/hackthebox-format/
4. Independent walkthrough: https://erichogue.ca/2023/09/HTB/Format
5. Upstream microblog source observed in the original Gitea instance at `microblog.htb:3000/coop` (as documented by the primary writeup). The original instance/repository availability and downloadable source must be checked before implementation; do not assume it is still online.

## Verified original attack path

The following is supported by the primary writeup and must be treated as the reference behavior. Exact versions and implementation details still require source/image-level confirmation before they are locked.

1. **Normal Web application:** a PHP microblog service supports registration, login, creating per-user blog sites, editing content sections, and public blog viewing. An example blog is present. A Gitea instance exposes the microblog source.
2. **Web file read / write:** the edit handler accepts a user-controlled content identifier, writes to that path, and appends it to the content ordering file. When the write is denied, the path is still added to the render list, allowing the application to read files accessible to the PHP-FPM identity.
3. **Nginx proxy-to-Redis boundary:** a regex location builds a `proxy_pass` destination from user-controlled path components. Nginx's Unix-socket URL handling allows requests to reach the local Redis Unix socket and modify the current user's Redis hash, including its Pro entitlement.
4. **Pro-only application behavior:** the Pro entitlement provisions an uploads directory and enables the image-upload feature. The original write path can then place PHP in that executable upload directory, producing a real PHP-FPM execution foothold as the web-service identity.
5. **User transition:** the local Redis database contains the Cooper account profile and a password reused for the Linux account. The original path reaches the `cooper` user and its User Flag.
6. **Root transition:** `cooper` can run the Python `license` utility through sudo. The utility formats user-controlled profile fields into a Python format string; an attribute traversal in that format string exposes the module/global secret, which is reused for root access and the Root Flag.

## Important exclusions / fidelity decisions

- Do not use either of the two unintended race-condition / Nginx content-location bypasses described in the primary writeup's Beyond Root section as the intended route. The intended route is the file-read/write + Nginx Unix-socket proxy + Redis entitlement chain.
- Do not replace the Redis Unix-socket interaction with a fake API, direct database update endpoint, hardcoded Pro flag, or test-only route.
- Do not replace the real Python format-string behavior with a string-match trigger or simulated secret disclosure.
- Do not expose Redis, Gitea, or other internal-only services as additional player-facing ports unless the original attack path requires them. The original Gitea service is part of the discoverable source surface and its reachability must be reproduced deliberately.
- Do not use `*.htb` hostnames in the platform image or Challenge text. Select a project-owned reserved training domain and define the required host-routing behavior. Preserve the original virtual-host/subdomain discovery lesson only where it is genuinely part of the chosen Challenge scope.
- No container escape, privileged container, Docker socket mount, host filesystem mount, or host-kernel dependency.

## Source and version verification before implementation

- Inspect the candidate source mirror `bgrewell/microblog` at commit `1d04f4750bdbf245c589f1b3266a7c29c6508218` against the 0xdf source excerpts and independent writeups. Its file tree includes `microblog/app`, `microblog-template`, `microblog/sunny`, `microbucket`, `pro-files`, and `html`; PHP file read/write and Pro upload code match the documented behavior. Provenance is not independently authenticated and the repository has no LICENSE file. Obtain permission/clarify licensing before copying source verbatim; otherwise use it as technical reference and implement a clean-room reconstruction.
- Verify the original Gitea version from the retired instance/source evidence; current writeups confirm Gitea but do not establish a reliable exact version. Do not guess or pin a version from an unverified screenshot.
- Verify PHP/PHP-FPM, PHP Redis extension, Redis, Nginx, Python and relevant Python dependencies. The primary writeup identifies Nginx 1.18.0 and a Debian 11-era host; PHP-FPM socket paths and the actual Python package versions must be confirmed rather than inferred.
- Debian 11 is now an old/EOL base. Prefer a maintained Debian base only if the historical vulnerable behavior can be reproduced faithfully; otherwise use pinned archived packages with documented provenance and build-time retrieval, not runtime network downloads. Do not silently substitute a patched dependency.
- Preserve original behavior where it is security-relevant. Any unavoidable reconstruction must be disclosed in this README and must not be presented as a byte-for-byte original image.

## Proposed Challenge boundaries (provisional)

- **Web:** start directly at the published Web application entry. Cover the application-level file read/write and the Nginx-to-Redis trust-boundary abuse through the real Pro-only upload behavior and Web execution objective. Do not require a port scan as a Web Challenge prerequisite. The exact stopping point and Flag placement will be chosen after the real app and data model are implemented.
- **User:** independently start from the clean target and cover the required reconnaissance and real Web foothold path through the Cooper account boundary. No dependency on Web Challenge completion state.
- **Root:** independently start from the clean target and cover the real path required to reach Cooper, then the sudo Python format-string boundary and root objective. No pre-existing shell or credential is assumed.
- The number of Flags and Quiz questions is not fixed. Add a Flag only for a meaningful, independently verifiable business or privilege boundary; use Questions for reconnaissance and conceptual checkpoints.

## Business and data model to implement

Model the actual microblog product rather than a vulnerability-only landing page:

- Accounts and profile fields used by registration/login and Redis-backed identity.
- Per-user site ownership and site-name uniqueness.
- Blog sections/content ordering, editable content and public rendering.
- Pro entitlement and the real feature differences it controls.
- Image upload lifecycle and per-site upload storage.
- Gitea source browsing/repository surface, with the relevant source revision.
- Internal Redis state and Unix socket access; Redis must not be exposed as a public player service.
- Root license manager data and its relationship to Redis profile fields.

Seed normal public/example content and the original-style Cooper profile deterministically. Keep the initial data distinct from any data created by E2E exploitation. Initialization must be idempotent and persistence/restart behavior must be tested.

## Engineering and acceptance gates

1. Source lock: exact upstream repository/revision, license, component versions, reconstruction boundaries.
2. Real business: register, login, logout, create a blog, edit/render content, view the example blog, and exercise the Pro image workflow normally.
3. Fresh-state data contract: required accounts, site records, content files, Redis hashes/lists and relations are present and consistent; tests must not create missing seed data before asserting it.
4. Real vulnerability checks: file read, write, Nginx Unix-socket proxy behavior, Redis entitlement modification, Pro upload behavior, PHP execution identity, credential transition, Python format-string secret exposure.
5. Negative controls: unauthorized/non-Pro upload behavior; direct unauthenticated access to private data; direct access to Redis socket from the attacker network; patched/mitigated control for the relevant Nginx or application boundary where practical.
6. Independent non-root player-side E2E for every distinct Flag, starting from clean target state and using only player-reachable network interfaces. No `docker exec`, target file mounts, direct DB reads or test-only backdoors to obtain Flags.
7. Full build/start/healthcheck, browser business smoke, restart/persistence, image credential scan, and relevant repository-wide CI.
8. Measure final image size, startup time, steady-state memory, process count and exposed ports.

## Current status

- [x] Confirmed `format` is not present in `main/labs` and no existing `format` Lab branch was found at preparation time.
- [x] Created dedicated branch from current `main`.
- [x] Reviewed the primary public writeup and two independent walkthrough references.
- [x] Locate a candidate source mirror and verify the relevant PHP behavior against the primary writeup.
- [ ] Authenticate mirror provenance and obtain reuse permission or a verified license; no LICENSE file is present.
- [ ] Verify all component versions and licenses.
- [ ] Implement the complete normal business application and data model.
- [ ] Implement the real vulnerable behavior and versioned Flags.
- [ ] Write player Challenges and Guided Mode Quiz/Hint.
- [ ] Complete clean-state player E2E and engineering CI.

## Evidence notes

The primary writeup documents:
- Main Web behavior, source exposure and file read/write: sections around lines 137–406.
- Nginx proxy-to-Unix-socket and Redis Pro modification: around lines 511–623.
- Pro upload and PHP execution: around lines 625–699.
- Redis credential reuse and User stage: around lines 701–792.
- sudo Python format-string secret disclosure and Root stage: around lines 794–951.
- Unintended race condition and Nginx location bypasses: Beyond Root around lines 953–1060.

Primary source: https://0xdf.gitlab.io/2023/09/30/htb-format.html
