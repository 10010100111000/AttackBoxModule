# Chemistry Lab Plan

> Status: implementation in progress on `lab/htb-chemistry-single-machine`.
> Source: [HTB Chemistry — 0xdf](https://0xdf.gitlab.io/2025/03/08/htb-chemistry.html).

## Product scope

- One Linux target image and one target container.
- Preserve the original Chemistry learning chain and the real vulnerable components; do not replace either vulnerability with a mock parser, synthetic endpoint, or simulated service.
- Reconstruct ordinary user-facing application workflows as well as the exploit path.
- Two progressive Flags and two Challenges are planned: Web foothold/User, then Linux privilege escalation/Root.
- Worker deployment and platform-side operations are outside this Lab's scope.

## Intended attack chain

### Web foothold — User Flag

1. Discover the public Flask CIF Analyzer on TCP/5000.
2. Use its normal account and CIF upload/analysis workflow.
3. Pin a genuinely affected `pymatgen` release before 2024.2.20 and preserve the vulnerable `JonesFaithfulTransformation.from_transformation_str()` parsing path (CVE-2024-23346).
4. Obtain execution as the application account through a malicious CIF file.
5. Recover the real account credential material from the application's SQLite database, crack it offline, and authenticate as `rosa` over OpenSSH.
6. Retrieve the User Flag as `rosa`.

### Linux privilege escalation — Root Flag

1. Enumerate local services from the foothold and identify the monitoring site bound only to loopback (TCP/8080).
2. Reach it using a player-controlled SSH local port forward; do not expose the internal service on a public interface.
3. Preserve the actual vulnerable static-file route using `aiohttp 3.9.1` and `follow_symlinks=True` (CVE-2024-23334).
4. Use the path traversal to retrieve the root SSH private key from the target filesystem.
5. Authenticate to the same target as root and retrieve the Root Flag.

## Realism and fidelity requirements

- Match the public Flask app.py listing: User(id, username, password) and Structure(id, user_id, filename, identifier); registration auto-logs in, login checks the MD5 value, upload stores identifier_filename, View calls CifParser.parse_structures(), and Delete removes both the row and file.
- Render the original analysis data: formula, lattice a/b/c and angles, volume, density, and each atomic site's fractional x/y/z. Preserve the original fixed-silicon density calculation rather than silently changing observed behavior.
- Flask routes, authentication, CIF uploads, file validation, analysis result rendering, and ordinary navigation must work as a coherent application; avoid a one-page exploit-only facade.
- The CIF must be processed by the real pinned `pymatgen` package and vulnerable code path. Keep a benign valid CIF sample for normal business regression.
- SQLite must be the live application data store used by the application, not a detached flag database.
- OpenSSH must be real and usable for the `rosa` and root transitions. Password authentication and authorized keys must reflect the intended chain; do not add a synthetic SSH stage.
- The aiohttp monitor must be a separate real process bound to `127.0.0.1:8080`, with its own ordinary page/assets and the vulnerable static handler. It must not listen on `0.0.0.0` or be exposed directly by Docker.
- Keep both services and all state in one target container. Use a proper init/process supervisor and health checks; no privileged mode, Docker socket, host mounts, or test-only target endpoints.
- The upstream writeup is the primary behavioral reference. Original source availability and any reconstruction differences must be stated in `source-lock.json`; do not claim byte-for-byte source fidelity without evidence.

## Flags and Challenges

- Generate immutable release Flags through the repository's existing versioned release process.
- Bake Flag values into the actual intended target locations and synchronize each exact value to its Challenge `quiz.answer`.
- Keep immutable source values under `/run/chemistry-secrets/` with root-only directory/file permissions. The entrypoint installs target files idempotently on every start; it must never delete the source values or expose them to UID 1001.
- Do not generate or rotate Flags at container startup.
- The Web Challenge covers CIF upload/parser execution and the User Flag. The Linux privilege-escalation Challenge is progressive: it reuses the same User Flag as its prerequisite, then adds the loopback service/tunnel, aiohttp traversal, root SSH and Root Flag. Players must be able to solve both stages from a fresh target instance; do not assume Challenge state is persisted between launches.
- Only expose a stage after its real player-side E2E has passed.

## Acceptance gates

1. Build one target image; start one target container; verify health, ports and restart behavior.
2. Exercise normal registration, login, valid CIF upload, analysis results, history/records and monitoring-site navigation.
3. Verify exact dependency versions and vulnerable source behavior for both CVEs.
4. From an independent unprivileged player, complete the real CIF-to-`rosa` chain and retrieve the User Flag.
5. From the resulting foothold, establish the local forward, exploit the internal aiohttp route, SSH as root and retrieve the Root Flag.
6. Verify immutable manifest, baked target values, Challenge answers, generated writeups and curriculum mapping.
7. Publish only the target image through the existing main-branch GHCR workflow after merge.

## Validation status

The complete player-side chain passed in [CI #47217298213](https://github.com/10010100111000/AttackBoxModule/actions/runs/47217298213): normal Flask business, CIF-triggered pymatgen RCE, live SQLite hash recovery, SSH as rosa and User Flag, SSH local forwarding, aiohttp 3.9.1 traversal, root SSH private key, Root Flag, exact immutable Flag comparison and restart health all passed.

The next run [CI #47218016158](https://github.com/10010100111000/AttackBoxModule/actions/runs/47218016158) also passed the full chain after adding root-only immutable Flag source files and idempotent restart installation. Its only failure was the workflow's final automatic git push: the branch advanced while CI was running, so the runner's generated Flag commit was rejected as non-fast-forward. The target build, business tests, full attack chain, secret-readability checks and restart-health checks all passed. A clean run on a stable branch head is required to commit the generated Flag manifest/answers and derived Challenge writeups.

The CIF test preserves the original PoC's whitespace around Python function calls. Its callback uses the attacker's numeric container IP because the parser's implicit-multiplication rewrite can alter a hostname containing an `a` followed by `c`; the SQLite file is passed to curl via a shell-resolved file path so curl sends a known Content-Length. The test client uses `curl --path-as-is` for aiohttp traversal because ordinary URL clients normalize `../` before transmission. These are test-harness compatibility details; the vulnerable pymatgen and aiohttp code paths remain unmodified.

## Source references

- [0xdf HTB Chemistry](https://0xdf.gitlab.io/2025/03/08/htb-chemistry.html)
- [pymatgen GHSA-vgv8-5cpj-qj2f](https://github.com/advisories/GHSA-vgv8-5cpj-qj2f)
- [aiohttp GHSA-5h86-8mv2-jq9f](https://github.com/advisories/GHSA-5h86-8mv2-jq9f)
- [NVD CVE-2024-23334](https://nvd.nist.gov/vuln/detail/CVE-2024-23334)
