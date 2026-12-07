# HTB Titanic — TryToPwn Lab

## Current status

**Status: implementation in progress** on `lab/htb-titanic`, based on `main` after Oouch PR #249 merged (merge commit `eab2695d58f1520b3e28f1e6eb8ee40b9fa81700`).

This is a faithful single-machine Linux reconstruction. The target will use one Docker image and one target container. Gitea, Flask, Apache, OpenSSH and the root scheduled task run inside that container; no Docker daemon, privileged container or host escape is part of the exercise.

## Upstream evidence

- [Hack The Box — Titanic](https://www.hackthebox.com/machines/titanic): retired Linux / Easy machine, released 15 February 2025. Its synopsis confirms the booking site, hidden Gitea vhost, arbitrary file read, Gitea SQLite credential recovery, SSH and ImageMagick root path.
- [7Rocky — HTB Titanic](https://7rocky.github.io/en/htb/titanic/): observed ports and versions, booking flow, Gitea version, data mount and ImageMagick version.
- [Xan — HTB Titanic](https://xanruth.github.io/posts/hackthebox-titanic/): original Flask `/download` route and `os.path.join(TICKETS_DIR, ticket)` behavior; Gitea database path and PBKDF2 parameters; root-owned image-identification script.
- [ImageMagick GHSA-8rxc-922v-phg8](https://github.com/ImageMagick/ImageMagick/security/advisories/GHSA-8rxc-922v-phg8): the exact AppImage-specific empty-path vulnerability and PoC.
- [NVD CVE-2024-41817](https://nvd.nist.gov/vuln/detail/CVE-2024-41817): CWE-427 classification and affected-version information.
- [Gitea v1.22.1 release](https://github.com/go-gitea/gitea/releases/tag/v1.22.1): upstream binary used for the Gitea service.

### Confirmed original behavior

- Public host: `titanic.htb`; second virtual host: `dev.titanic.htb`.
- Observed public services: TCP/22 OpenSSH 8.9p1 (Ubuntu package line `3ubuntu0.10`) and TCP/80 Apache 2.4.52. Public HTTP fingerprints also identify Werkzeug 3.0.3 / Python 3.10.12.
- The booking form creates a JSON ticket and downloads it through `/download?ticket=<id>.json`.
- The disclosed Flask handler joins `TICKETS_DIR` and the supplied ticket without constraining the resolved path. An absolute path therefore replaces the base directory and permits arbitrary local file reads.
- The hidden Gitea instance is version 1.22.1. Public repositories include `flask-app` and `docker-config`. The latter discloses a Gitea data mount rooted at `/home/developer/gitea/data`, UID/GID 1000 and the SQLite database at `/home/developer/gitea/data/gitea/gitea.db`.
- The developer account hash uses Gitea's `pbkdf2$50000$50` format (PBKDF2-HMAC-SHA256, 50,000 iterations); public writeups demonstrate recovery of the password and SSH access as `developer`.
- Root runs `/opt/scripts/identify_images.sh`, which changes into `/opt/app/static/assets/images`, truncates `metadata.log`, then runs `/usr/bin/magick identify` over JPG files. The directory is writable by `developer`.
- The observed ImageMagick build is `7.1.1-35 Q16-HDRI x86_64 1bfce2a62:20240713`. The CVE is specifically associated with the upstream **AppImage** wrapper's empty `LD_LIBRARY_PATH` / `MAGICK_CONFIGURE_PATH` entries. A distro-packaged ImageMagick build is not an equivalent reproduction.

Ubuntu 22.04 Jammy is the implementation baseline inferred from the observed OpenSSH 8.9p1 Ubuntu 3ubuntu0.10 and Apache 2.4.52 package fingerprints. The upstream machine's exact `/etc/os-release` was not independently obtained; this is recorded as a package-fingerprint inference, not a directly observed fact.

## Source-first reuse and reconstruction

| Component | Source / version | Decision |
|---|---|---|
| Gitea | Official Gitea v1.22.1 Linux amd64 release; MIT | Reuse the official binary and native SQLite support. Seed the two public repositories using the actual Gitea web/API and Git transport. |
| Flask / Werkzeug | Flask 3.0.3, Werkzeug 3.0.3; BSD-3-Clause | Reconstruct the original small booking application from the disclosed source excerpt and observed browser flow. The original Gitea-hosted repository is not independently downloadable now; do not claim byte-for-byte source identity. |
| Python | 3.10.12 | Match the public HTTP fingerprint. |
| Apache | 2.4.52 Ubuntu Jammy package line | Use two name-based virtual hosts and proxy to the local Flask and Gitea services. |
| OpenSSH | 8.9p1 Ubuntu Jammy package line | Provide the original `developer` SSH account and password authentication. Exact historical Ubuntu package revision remains subject to archive availability. |
| ImageMagick | Official `ImageMagick-d775d2a-gcc-x86_64.AppImage`, tag 7.1.1-35 | Reuse the exact vulnerable upstream AppImage artifact, not the distribution package. Validate its execution mode and working-directory library search behavior in CI. |
| Website visuals | Original site screenshots / public booking flow | Reconstruct a small local-only cruise-booking presentation. No external CDN or runtime asset download. |

The original `docker-config` repository also contains a MySQL compose file, but the published attack path does not require an exposed MySQL service. It will be preserved as repository content only; no extra MySQL daemon/container will be started.

## Intended target layout

- One Ubuntu 22.04 container.
- Apache on TCP/80:
  - `titanic.htb` proxies to the Flask booking app.
  - `dev.titanic.htb` proxies to Gitea.
- Flask listens only on loopback TCP/5000; Gitea listens only on loopback TCP/3000.
- OpenSSH on TCP/22 for `developer`.
- Gitea SQLite data remains at the original disclosed path under `/home/developer/gitea/data`.
- Root cron invokes the original-style image identification script from the developer-writable image directory.
- No nested Docker, host mounts, privileged mode, container escape or Worker deployment.

## Normal Web behavior to verify

| Entry | Expected ordinary behavior |
|---|---|
| `/` | Cruise landing page, navigation and booking form |
| `/about` | Cruise / ship information |
| `/contact` | Contact information |
| `/book` | Validate booking details, persist a JSON ticket and redirect to its download |
| `/download?ticket=<id>.json` | Download the generated booking JSON |
| `dev.titanic.htb/` | Gitea login, registration and public repository browsing |
| `/developer/flask-app` | Public application source repository |
| `/developer/docker-config` | Public deployment configuration repository |

The application must retain normal booking behavior and the original file-read defect. Do not expose the hidden Gitea hostname, database path, vulnerable parameter or attack sequence in the player-facing Challenge.

## Flag and Challenge design

The original machine has the User and Root system Flags. Public research also records that the Web file-read flaw can read `/home/developer/user.txt` directly on the original target; this is an unintended shortcut, not a separate original Web Flag. Preserve this behavior only if the reconstructed process permissions reproduce the documented access boundary. Do not invent a third Flag merely to force a Web/User split.

The likely Challenge layout is a focused Web Challenge reusing the User Flag for the file-read objective, plus a cumulative machine Challenge containing User and Root stages. Final names, categories and answers will be fixed only after the actual image, permissions and player paths are verified.

## Acceptance gates

1. Build and start the single target image without privileged mode or host mounts.
2. Verify both virtual hosts, normal booking persistence/download, Gitea repository browsing, SSH and container health.
3. Verify the LFI against harmless files and the actual Gitea database path; confirm no test-only file-read route exists.
4. Verify the live Gitea hash format and that the seeded credential authenticates through ordinary SSH.
5. Verify the official ImageMagick AppImage reports the observed build and that the root scheduled task loads a test shared library from the intended writable working directory as UID 0.
6. Retrieve each released Flag through its actual player path and compare it with the immutable release manifest and Challenge answers.
7. Verify restart persistence, Flag permissions, service identities, image size and steady-state memory/PID footprint.

Any unverified upstream details or deviations must remain explicit in this README and the generated Lab writeup.
