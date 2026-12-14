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
- The original HTML exposes **12 selectable photos**. Earlier versions shipped only four generated gradients, which were not credible photo choices and materially simplified normal printer use. This version restores all 12 original form filenames and downloads seeded photographic placeholders from [Lorem Picsum](https://picsum.photos/) during the Docker build. They are **not the original photographs**; the original form filenames are retained only for route and form compatibility. The files are baked into `source_images/` and `public/ui_images/`, so the running target makes no external requests. `identify` verifies that each response is a JPEG. The build still depends on the external image service being reachable, and the repository does not currently pin per-image SHA-256 digests or preserve individual photographer metadata. See the original [12-image form evidence](https://blog.federicofantini.net/blog/2022/11/30/Photobomb.html).
- Runtime is Alpine/Ruby 2.7 + Nginx + ImageMagick + OpenSSH. Service fingerprints differ from the original Ubuntu/Nginx host; the web routes, command injection and sudo path-hijack semantics are preserved.

- The original `photobomb.js` hardcoded `photobomb.htb` in a tech-support link. The clue and conditional behavior are unchanged, but the link now uses the browser's current host and protocol, so the normal navigation works under trytopwn's configured address without asking players to resolve the upstream HTB domain.

## Ordinary Web functionality (2026-12-03)

The original lab preserved its printer endpoint and authentic Sinatra / ImageMagick behavior, but lacked everyday franchise browsing. To avoid making the sole meaningful link the vulnerability entry point, the reconstruction now includes a functional public product catalogue, server-side price estimator with input validation, browseable image gallery with working direct previews, and a print-help page. These are normal business features; they do not create another vulnerability or affect the original print route and exploit chain. Links to implemented pages resolve to real endpoints; unavailable order tracking is rendered as non-interactive status text rather than a fake link or 404 route. This is a practical expansion, **not a claim that HTB shipped the additional pages**. The images do not need to be the original images; working previews and conversion matter more than matching artwork.

The health check verifies the catalog, estimate validation, gallery, help, safe placeholder navigation, and existing authenticated printer separately. It does not require a database or additional container.

## Challenge reuse

Three learner-facing Challenges share this one Lab image and the same Sinatra / ImageMagick / sudo environment:

- [Photobomb](../../challenges/photobomb/Photobomb.md): integrated User and Root path.
- [Image Conversion](../../challenges/photobomb-image-conversion/image-conversion.md): focused command-injection objective.
- [Maintenance Path](../../challenges/photobomb-path-hijack/path-hijack.md): focused sudo PATH-hijack objective.

Each Challenge must be solvable from a clean target instance. In particular, Maintenance Path includes the initial service discovery and Web foothold; it does not assume that the learner already has a wizard shell. The three Challenges reuse the corresponding User or Root Flag from the same image; no additional target image is created. The dedicated E2E workflow starts a separate fresh target for User-only, Root-only and integrated paths.

## Versioned Flags

Photobomb has two distinct objectives: `/home/wizard/user.txt` and `/root/root.txt`. `scripts/generate_photobomb_release.py` generates a versioned User/Root pair, writes the same values to `flags/user.txt` and `flags/root.txt`, creates `flags/releases/<version>.json`, and synchronizes all three Challenge answers. The Dockerfile bakes those seeds into the target image with their intended ownership and permissions. Entrypoint only checks the baked files; it does not generate, rotate or accept runtime Flag overrides.

Rebuilding the same release version reuses its Manifest. A new release version generates a new pair. The CI workflow verifies that Manifest, image seeds and Challenge answers are identical.

### First main-branch release

Release 0.1.0 is already committed in `main`: its Manifest, image-baked User/Root seeds and the three Challenge Flag answers are present in the repository. For a future release, run **Actions → Photobomb versioned Flags and independent Challenge E2E → Run workflow** on `main` with a new version. Re-running an existing version reuses its Manifest; it does not rotate the published answers.

## Acceptance

`.github/workflows/photobomb-e2e.yml` builds one target image, a temporary desktop Chromium browser and a separate non-root attacker. Browser acceptance runs on its own clean target instance; the User-only, Root-only and integrated Challenge paths then each run against a separate newly started target on an internal-only Docker network.

The browser uses a fixed 1440×1000 desktop viewport and verifies homepage navigation, six product cards, the server-side price estimate and input validation, all twelve local images, full-size photo preview, help links, HTTP Basic Authentication, accessible photo choices and a real ImageMagick PNG print download. Screenshots are retained as a CI artifact. Mobile viewport/device testing is intentionally out of scope.

The independent attacker verifies normal ImageMagick conversion, real system() command injection as wizard, the native sudo SETENV rule, the cleanup script's relative find lookup, PATH Hijacking, UID 0 and the exact versioned Flags. CI separately proves:
- User-only: fresh target → Web command injection → exact User Flag.
- Root-only: fresh target → Web foothold → sudo SETENV → PATH Hijacking → exact Root Flag, without reading or requiring User Flag completion.
- Integrated: fresh target → User Flag → Root Flag.

Latest evidence: [Photobomb independent Challenge E2E #49007333619](https://github.com/10010100111000/AttackBoxModule/actions/runs/49007333619). The separate [Lab image build and health check #49007333688](https://github.com/10010100111000/AttackBoxModule/actions/runs/49007333688) also passed.

Measured in the E2E run:
- Target image: **75,758,064 bytes** (about 72.3 MiB).
- Independent attacker image: **18,092,836 bytes** (about 17.3 MiB).
- Target runtime: **25.39–25.60 MiB** memory and **10 PIDs**, against limits of 192 MiB and 128 PIDs.

No docker exec, target filesystem mount or runtime Worker Flag injection is used.

Resource targets: **<= 140 MiB image, <= 192 MiB memory, <= 128 PIDs**. The latest CI run measured about 72.3 MiB for the target image, 25.39–25.60 MiB runtime memory and 10 PIDs.
