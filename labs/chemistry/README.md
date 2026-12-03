# HTB Chemistry — TryToPwn Lab

## Current status

Implementation is in progress on `lab/htb-chemistry-single-machine`. This directory is one Linux target and one target container; the disposable E2E player is not part of the published image.

## Intended real attack path

1. Public Flask CIF Analyzer on TCP/5000 supports registration, login, CIF upload and structure viewing.
2. The structure-view route parses the uploaded CIF using the genuinely vulnerable `pymatgen` implementation (CVE-2024-23346), yielding execution as `app`.
3. The live SQLite database contains the application's user records and MD5 password hashes. Recovering the `rosa` credential enables real OpenSSH access and the User Flag.
4. The host runs a separate root-owned aiohttp 3.9.1 monitoring dashboard on `127.0.0.1:8080`. The service account is blocked from directly connecting to it by an owner-based OUTPUT rule; an SSH local forward from the `rosa` account reaches it.
5. Its actual static route uses `follow_symlinks=True`, preserving CVE-2024-23334. Traversal reveals the root SSH private key, which authenticates to the same target and exposes the Root Flag.

## Pinned vulnerable components

- Python 3.9.5 / Flask 2.2.5 / Werkzeug 2.2.3 (reconstruction pins; exact original Flask app source is not public).
- `pymatgen==2023.12.18` (before fixed 2024.2.20; CVE-2024-23346).
- `aiohttp==3.9.1` (before fixed 3.9.2; CVE-2024-23334).

## Fidelity boundaries

The public writeup includes route behavior and relevant source excerpts, but the complete original application source is not currently available. This implementation reconstructs the observed application workflows and monitor UI. It does not claim byte-for-byte source identity. Version and behavioral differences are recorded in `source-lock.json`.

## Build

The Dockerfile builds a single target image. Runtime requires a narrowly scoped `NET_ADMIN` capability to install the owner-based firewall rule that prevents UID 1001 (`app`) from connecting directly to the root-owned loopback monitor. The image does not require privileged mode, Docker socket access, host mounts, or a test-only endpoint.

~~~sh
docker build -t ttp-chemistry:local -f labs/chemistry/Dockerfile labs/chemistry
docker run -d --name ttp-chemistry --cap-drop ALL --cap-add NET_ADMIN --memory 1400m --cpus 2 --pids-limit 256 -p 5000:5000 -p 2222:22 ttp-chemistry:local
docker inspect -f '{{.State.Health.Status}}' ttp-chemistry
~~~

The release and E2E workflow is still being implemented. Do not mark any Flag stage complete until a separate unprivileged player proves the actual exploit and retrieves the exact Flag.
