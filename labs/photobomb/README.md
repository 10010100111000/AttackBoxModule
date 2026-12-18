# Photobomb — Sinatra / ImageMagick command injection (test lab)

> Retired HTB machine reconstruction using genuine Ruby/Sinatra, ImageMagick, sudo and OpenSSH components. This is not an official HTB image.

## Player discovery path

1. Nmap finds HTTP/80 and SSH/22. The landing page is the Photobomb franchise introduction; it does not disclose the vulnerable parameter.
2. Inspect page source and `photobomb.js`. It contains the tech-support Basic Auth credentials `pH0t0:b0Mb!`. `/printer` is protected by real Nginx HTTP Basic Auth.
3. The printer page lists photographs and dimensions. Submit a normal request first and observe that ImageMagick really converts the selected JPEG.
4. The Sinatra `POST /printer` handler validates `filetype` with the prefix regex `^(png|jpg)` but concatenates the untrusted value into a shell command passed to `system()`. A suffix such as `; touch ...` executes as `wizard`. This is actual command injection through a real ImageMagick command, not a simulated success endpoint.
5. Inspect `/opt/cleanup.sh` and `/opt/.bashrc`. `wizard` has `sudo SETENV: NOPASSWD: /opt/cleanup.sh`. The script calls `find` without an absolute path; a writable earlier PATH entry hijacks it and executes as root.
6. Read `/home/wizard/user.txt` and `/root/root.txt` after the corresponding privilege boundary.

## Fidelity and provenance

- The public HTB writeups expose the original route semantics, HTML, JavaScript credential clue, cleanup script and Bash configuration. The original app source is not released as an official repository; the Sinatra implementation here is an independently authored reconstruction of the observed behavior.
- Writeups: https://0xdf.gitlab.io/2023/02/11/htb-photobomb.html ; https://docs.secopsbear.com/ctf/HTB-Retired/htb-photobomb/ ; https://github.com/TomerSitton/CTFs/tree/main/HackTheBox/Photobomb
- Official retired machine page: https://www.hackthebox.com/machines/photobomb
- The original HTML exposes **12 selectable photos**. Earlier versions shipped only four generated gradients, which were not credible photo choices and materially simplified normal printer use. This version restores all 12 original form filenames and loads twelve photographic substitutions during the Docker build from deterministic [Lorem Picsum](https://picsum.photos/) URLs. Files are baked into `source_images/` and `public/ui_images/`, so the running target makes no external requests. These are explicitly **not the original photographs**. Their upstream content and license metadata are not pinned, so the source lock records this as a provenance gap rather than claiming they are the original Unsplash assets. Author-derived filenames are preserved for route and form fidelity only. `identify` verifies each downloaded file is a genuine JPEG; CI must build the image to verify availability. See the original [12-image form evidence](https://blog.federicofantini.net/blog/2022/11/30/Photobomb.html).
- Runtime is Alpine/Ruby 2.7 + Nginx + ImageMagick + OpenSSH. Service fingerprints differ from the original Ubuntu/Nginx host; the web routes, command injection and sudo path-hijack semantics are preserved.

- The original `photobomb.js` hardcoded `photobomb.htb` in a tech-support link. The clue and conditional behavior are unchanged, but the link now uses the browser's current host and protocol, so the normal navigation works under trytopwn's configured address without asking players to resolve the upstream HTB domain.

## Ordinary Web functionality (2026-12-03)

The original lab preserved its printer endpoint and authentic Sinatra / ImageMagick behavior, but lacked everyday franchise browsing. To avoid making the sole meaningful link the vulnerability entry point, the reconstruction now includes a functional public product catalogue, server-side price estimator with input validation, browseable image gallery with working direct previews, and a print-help page. These are normal business features; they do not create another vulnerability or affect the original print route and exploit chain. Links to implemented pages resolve to real endpoints; unavailable order tracking is rendered as non-interactive status text rather than a fake link or 404 route. This is a practical expansion, **not a claim that HTB shipped the additional pages**. The images do not need to be the original images; working previews and conversion matter more than matching artwork.

The health check verifies the catalog, estimate validation, gallery, help, safe placeholder navigation, and existing authenticated printer separately. It does not require a database or additional container.

## Challenge reuse

Three learner-facing Challenges share this one Lab image and the same Sinatra / ImageMagick / sudo environment. Each Challenge starts from the public HTTP/80 entry and repeats any prerequisite steps it needs:

- [Photobomb](../../challenges/photobomb/Photobomb.md): integrated User and Root path.
- [Image Conversion](../../challenges/photobomb-image-conversion/image-conversion.md): focused command-injection objective.
- [Maintenance Path](../../challenges/photobomb-path-hijack/path-hijack.md): focused sudo PATH-hijack objective.

The focused Challenges reuse the corresponding User or Root Flag from the integrated Challenge; they do not create separate target images. `Image Conversion` stops after the User Flag. `Maintenance Path` repeats the Web foothold from a clean target, then continues through the sudo PATH boundary to Root.

## Component and asset provenance

Direct runtime versions, vulnerable behavior, public references, image substitutions and known pinning gaps are recorded in `labs/photobomb/source-lock.json`.

## Versioned Flags

Photobomb has two distinct objectives: `/home/wizard/user.txt` and `/root/root.txt`. `scripts/generate_photobomb_release.py` generates a versioned User/Root pair, writes the same values to `flags/user.txt` and `flags/root.txt`, creates `flags/releases/<version>.json`, and synchronizes all three Challenge answers. The Dockerfile bakes those seeds into the target image with their intended ownership and permissions. Entrypoint only checks the baked files; it does not generate, rotate or accept runtime Flag overrides.

Rebuilding the same release version reuses its Manifest. A new release version generates a new pair. The CI workflow verifies that Manifest, image seeds and Challenge answers are identical.

### First main-branch release

After merging this Lab, manually run **Actions → Photobomb versioned Flags and single-instance command injection E2E → Run workflow** on branch `main` with version `0.1.0`. The workflow builds and tests the image with that baked Flag pair, then commits the matching release Manifest, image seeds and all three Challenge answers. Re-running `0.1.0` reuses the same pair; use a new version to create a new pair.

## Acceptance

\`.github/workflows/photobomb-e2e.yml\` builds one target image, one temporary desktop Chromium browser and one separate non-root attacker, then exercises one clean target instance over an internal-only Docker network. The browser runs at a fixed 1440×1000 desktop viewport and clicks through Home → Products & prices → estimate → Photo gallery → full-size image preview → Help → authenticated printer. It verifies all twelve local images, the real server-side quote calculation, Basic Auth, accessible photo choices and an actual ImageMagick PNG download. The browser print uses 30x20 dimensions, distinct from the attacker's dimensions so the target's real \`resized_images\` cache cannot suppress a later exploit request. Screenshots are retained as a CI artifact. Mobile viewport/device testing is intentionally out of scope.

The independent attacker verifies reconnaissance, normal ImageMagick conversion, the real \`system()\` command injection as \`wizard\`, the native sudo \`SETENV\` rule, PATH hijacking through \`/opt/cleanup.sh\`, UID 0 and the exact versioned User/Root Flags. [The full single-instance attack chain passed](https://github.com/10010100111000/AttackBoxModule/actions/runs/46189363495). No \`docker exec\`, target filesystem mount or runtime Worker Flag injection is used.

Resource target: **<= 140 MiB image, <= 192 MiB memory, <= 128 PIDs**. CI reports measured values; do not treat these targets as measurements.
