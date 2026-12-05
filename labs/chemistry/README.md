# HTB Chemistry — TryToPwn Lab

## Current status

**Status: merged and published.** PR [#210](https://github.com/10010100111000/AttackBoxModule/pull/210) is merged into `main` (commit `d3f119e2fb47`). The Lab uses one Linux target image and one target container. The disposable player and CI callback service are test-only and are never published.

Latest main-branch full acceptance CI: [#47561293966](https://github.com/10010100111000/AttackBoxModule/actions/runs/47561293966) — **all checks passed**. The independent player completed the real CIF upload → pymatgen CVE-2024-23346 RCE → live SQLite credential recovery → SSH `rosa`/User Flag → SSH local forward → aiohttp CVE-2024-23334 traversal → Root SSH/Root Flag chain. Both Flags matched the immutable release manifest and Challenge answers.

The same run also passed the expanded Web checks: Home/Login/Register navigation, responsive CSS, the visible static sample-CIF download, dashboard upload/View/Delete controls, structure-page navigation, and the internal monitor's HTML/CSS/JS, harmless unavailable-control alerts and live List Services action. It also passed ordinary Flask business regression (registration, duplicate-user handling, invalid/valid login, missing-file and extension validation, malformed-CIF feedback, structure analysis, per-user isolation and deletion), `tini` PID 1 supervision, UID 1001/loopback firewall isolation, exact root-only Flag-source and destination ownership/modes, restart health, Flag permission persistence, and post-restart login plus persisted CIF-file/record analysis and deletion. The target image is 219,909,844 bytes (about 209.7 MiB); measured steady-state use is 107.4 MiB RAM / 12 PIDs with a 1.367 GiB CI memory limit. GHCR publication succeeded in [#47561294107](https://github.com/10010100111000/AttackBoxModule/actions/runs/47561294107). The immutable image `ghcr.io/10010100111000/attackbox-labs:chemistry-sha-35fa1c1b712d` was published with digest `sha256:6df0ef0db91f76e6c62f956a0ef044d95967a8f2829c1ecb36934258c2bec915`. The mutable `chemistry-latest` alias is advanced by later main-branch builds.

## Upstream evidence

- [0xdf — HTB: Chemistry](https://0xdf.gitlab.io/2025/03/08/htb-chemistry.html): observed ports, Werkzeug/Python versions, CIF parsing trigger, user database, SSH pivot, loopback monitor, iptables rule and original aiohttp source.
- [wangw115 — HTB Chemistry](https://wangw115.github.io/2025/01/07/HTB-Chemistry/): reproduces the full Flask `app.py` listing, including SQLAlchemy models, registration/login, upload, structure rendering, density calculation and deletion.
- [pymatgen GHSA-vgv8-5cpj-qj2f](https://github.com/advisories/GHSA-vgv8-5cpj-qj2f): CVE-2024-23346 and fixed version 2024.2.20.
- [aiohttp GHSA-5h86-8mv2-jq9f](https://github.com/advisories/GHSA-5h86-8mv2-jq9f): CVE-2024-23334 and fixed version 3.9.2.

The full upstream source repository has not been located. The Flask implementation follows the complete public `app.py` listing in the second writeup; templates and monitoring UI are reconstructed from public screenshots and the 0xdf source excerpt. This is not a claim of byte-for-byte identity.

## Application and ordinary business

The public CIF Analyzer listens on TCP/5000. Its normal application routes are:

| Route | Method | Expected behavior |
|---|---|---|
| `/` | GET | Landing page with login and registration |
| `/example.cif` | GET | Reconstruction download alias for the bundled sample CIF (the file is also available under Flask static resources) |
| `/register` | GET/POST | Create a user with MD5 password storage; successful registration logs the user in |
| `/login` | GET/POST | Authenticate against the live SQLite user table |
| `/logout` | GET | End the current session |
| `/dashboard` | GET | List only the current user's uploaded structures; link to the example CIF |
| `/upload` | POST | Validate the `.cif` extension, save the uploaded file and create its structure record |
| `/structure/<identifier>` | GET | Parse the CIF and display formula, lattice values, density and atomic site coordinates |
| `/delete_structure/<identifier>` | POST | Delete the current user's structure record and uploaded file |

The example CIF is served as a normal static/download resource. The internal `/healthz` test-only route has deliberately been removed; the container health check uses the real landing page.

The application uses the original table shape: `user(id, username, password)` and `structure(id, user_id, filename, identifier)`. User registration and login preserve the observed MD5 behavior. The 15 seeded database users and their published hashes match the public source evidence. Only `app` and `rosa` are Linux login accounts; the other database records are not system users.

The structure view uses the real `pymatgen.io.cif.CifParser.parse_structures()` path. It renders each parsed structure's formula, lattice parameters, volume, density and atom fractional coordinates. The original `calculate_density()` helper uses a fixed silicon atomic mass and atom count; that odd calculation is preserved rather than silently corrected.

## Intended attack path

1. Uploading a CIF stores it; the vulnerable parser is reached only when the player opens that structure's View page.
2. A malicious CIF reaches the actual `JonesFaithfulTransformation.from_transformation_str()` evaluation path in the pinned vulnerable pymatgen package (CVE-2024-23346), obtaining code execution as Linux user `app`.
3. The live SQLite database contains MD5 hashes. Recovering the `rosa` credential enables a real `su` or OpenSSH transition and the User Flag.
4. A separate root-owned aiohttp 3.9.1 site listens only on `127.0.0.1:8080`. The original iptables OUTPUT owner rule rejects TCP/8080 for UID 1001 (`app`); the player reaches the site as `rosa` through an SSH local port forward.
5. The monitor has only three server routes: `/`, `/list_services`, and `/assets/*`. The static route uses `follow_symlinks=True`, preserving CVE-2024-23334. The traversal exposes the root SSH private key, which grants a real root SSH session and the Root Flag.

The Start/Stop and Check Attacks controls show explicit unavailable alerts, matching the original monitor's nonfunctional UI behavior; no fake service-control or attack-event APIs are exposed. List Services is the only active monitor interaction and queries the live `/list_services` route. The CPU, memory and disk cards are reference status labels from the reconstructed page, not live telemetry.

## Pinned components and known differences

- Python 3.9.5 and Werkzeug 3.0.3 match the observed public HTTP headers.
- The original Flask package's exact version is not established; Flask 3.0.3 is an explicit reconstruction pin.
- `pymatgen==2023.12.18` is an implementation pin in the vulnerable range (before 2024.2.20); it is not claimed as the exact original installed version.
- `aiohttp==3.9.1` matches the observed monitor Server header.
- The target container uses Debian's Python 3.9.5 base rather than the original Ubuntu 20.04.6 host. The original OpenSSH package build is observed as 8.2p1 Ubuntu 4ubuntu0.11; the container uses the distro OpenSSH package available to its base image.
- Root SSH host/user keys are generated inside the target container at first start. The root private key is the real key used by sshd and its public half is installed as `authorized_keys`; the traversal reads that same file.

See `source-lock.json` for component versions, CVE boundaries, reconstruction choices and deviations.

## Build and resource constraints

The target is one container, with `tini` as PID 1 supervising the entrypoint and child services. Runtime requires the narrowly scoped `NET_ADMIN` capability to install the original owner-based OUTPUT firewall rule. It does not require privileged mode, a Docker socket, host mounts or a test-only target endpoint.

~~~sh
docker build -t ttp-chemistry:local -f labs/chemistry/Dockerfile labs/chemistry
docker run -d --name ttp-chemistry --cap-drop ALL --cap-add NET_ADMIN --memory 1400m --cpus 2 --pids-limit 256 -p 5000:5000 -p 2222:22 ttp-chemistry:local
docker inspect -f '{{.State.Health.Status}}' ttp-chemistry
~~~

Both Flag stages are accepted by the independent unprivileged player E2E. The CI also verifies that the app UID cannot read immutable Flag sources or destinations, and that both Flag destination files survive a container restart.
