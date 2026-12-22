# LinkVortex source lock

## Identity and evidence

- Platform: Hack The Box
- Machine: LinkVortex (Linux, Easy; retired 2025-04-12)
- Slug: `linkvortex`
- Official machine page: https://www.hackthebox.com/machines/linkvortex
- Primary technical reference: https://0xdf.gitlab.io/2025/04/12/htb-linkvortex.html
- Independent reference: https://dasian.github.io/posts/HTB-linkvortex/
- Upstream application: https://github.com/TryGhost/Ghost
- Upstream release: Ghost `v5.58.0`; source tag peeled commit `299cdb4387763f850887275a716153e84793077d`
- License: MIT; preserve LICENSE and notices.

## Confirmed vulnerability

- CVE: CVE-2023-40028
- Vendor advisory: https://github.com/TryGhost/Ghost/security/advisories/GHSA-9c9v-w225-v5rg
- Affected Ghost versions: <= 5.59.0; fixed in 5.59.1.
- The vendor describes authenticated symlink uploads in content import, allowing arbitrary OS file reads.
- The intended reconstruction must exercise Ghost's actual Admin API database/content import and its vulnerable ZIP/symlink extraction path. Do not replace this with a custom file-read route or simulated response.

## Source-derived original machine facts

- External services: HTTP and OpenSSH. Public Nmap evidence identifies OpenSSH 8.9p1 Ubuntu 3ubuntu0.10; Ubuntu 22.04.5 is shown by the shell transcript.
- Main site: `linkvortex.htb`, Ghost 5.58.0, BitByBit Hardware blog.
- Development site: `dev.linkvortex.htb`, static "Launching Soon" page with exposed `.git/`.
- The exposed repository is a Ghost source checkout with a custom `Dockerfile.ghost`, a `config.production.json`, and a modified Ghost authentication regression test. The test password is reused by the Ghost administrator account.
- The custom Dockerfile uses `FROM ghost:5.58.0`, copies `config.production.json` into `/var/lib/ghost/config.production.json`, and starts Ghost through a custom entrypoint.
- The Ghost production config discloses SMTP settings and the local mail identity. The SMTP password is reused by local SSH user `bob`.
- The Ghost CMS admin login is `admin@linkvortex.htb`; the original public reference demonstrates the reused credential from the exposed Git diff. These are training-machine facts, not credentials to reuse outside the isolated lab.
- The Ghost symlink upload discloses `/var/lib/ghost/config.production.json`, which contains bob's SMTP password.
- The root-stage script is `/opt/ghost/clean_symlink.sh`. Sudo permits `/usr/bin/bash /opt/ghost/clean_symlink.sh *.png` as any user without a password and preserves `CHECK_CONTENT`.
- The script checks a symlink target string for `etc` or `root`, moves allowed symlinks to `/var/quarantined/`, then optionally reads the moved path. It does not resolve a second symlink and is also raceable between check/move/read. Preserve the original script logic and permission boundary; do not hardcode a root response.

## Implementation decisions and unresolved gates

- One Linux Docker target with real Ghost 5.58.0, the required database, Apache reverse proxy, SSH and the privileged cleanup script.
- Preserve the main blog, public post browsing, Ghost login/admin normal workflows, development landing page and exposed Git repository as ordinary exploratory surfaces.
- The original host exposes only HTTP/SSH externally; database and Ghost upstream port must remain internal.
- The original host uses VHost discovery. In TryToPwn, map the initial HTTP entry directly by target IP:port where possible; retain the meaningful development VHost discovery as a real learning step. Do not require arbitrary hosts configuration merely to make the initial page load.
- Do not claim exact OS package revisions or the original image digest until independently verified.
- Pin the Ghost image by immutable digest or build from the pinned source tag and lock all dependencies. Verify the Ghost 5.58.0 ZIP extraction behavior against the vendor fix.
- Recover the exposed Git object set and exact custom files from the public technical evidence or upstream source; the original VM disk image is not available. Document reconstruction variance honestly.
- Verify the actual `clean_symlink.sh` source and permissions against the reference before marking Root fidelity complete.
- Measure image size, startup time, steady-state memory and PIDs after a reproducible build.
