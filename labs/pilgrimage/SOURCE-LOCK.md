# Pilgrimage — source and behavior lock

This file records durable source provenance, original behavior, and reconstruction constraints. Release state, CI evidence, progress, and completion status belong only in the central catalogs.

## Source provenance

- Public mirror of the exposed original application repository: https://github.com/ch3rv35CTF/pilgrimage
- Original application commit: `e1a40beebc7035212efdcb15476f9c994e3634a7`
- The repository contains the original PHP pages, Bulletproof upload library, vendor assets, and the 27,555,008-byte ImageMagick AppImage.
- Original ImageMagick output: ImageMagick 7.1.0-49 beta Q16-HDRI x86_64, build `c243c9281:20220911`.
- The build preserves the original source commit in exposed Git history. The only application behavior adaptations are the public result URL hostname (`pilgrimage.ttp`, while retaining the original on-disk `/var/www/pilgrimage.htb` paths) and server-log-only diagnostics for Bulletproof upload rejection. The player-facing response and exploit path remain unchanged.
- Binwalk 2.3.2 source is pinned to commit `0499019337796d69d37939a2e0e8b8d5a055ed21` (tag `v2.3.2`).

## Original attack path

1. The web root exposes a real Git repository. The original `index.php` accepts PNG/JPEG uploads and invokes the bundled `magick convert` binary to resize them to 50%.
2. ImageMagick 7.1.0-49 beta is vulnerable to CVE-2022-44268. A PNG `tEXt` chunk with keyword `profile` makes the image processor read a local file and preserve its bytes in a Raw profile type EXIF PNG metadata chunk. The output is downloadable.
3. The SQLite database is `/var/db/pilgrimage`. Its `users` table stores Emily's password in plaintext; that credential is reused for SSH.
4. Root runs `/usr/sbin/malwarescan.sh`. It watches `/var/www/pilgrimage.htb/shrunk/` for newly created files and invokes `/usr/local/bin/binwalk -e` against them.
5. Binwalk 2.3.2 contains CVE-2022-4510 in the PFS extractor. A crafted PFS entry can traverse outside the extraction directory. The public WalkingPath PoC exposes both a direct SSH-key write mode and a Binwalk-plugin mode. The TTP target preserves the real root-owned watcher, Binwalk extractor, and plugin loading path.

## Source-confirmed service footprint

- Debian 11
- OpenSSH 8.4p1 (Debian 5+deb11u1)
- nginx 1.18.0
- PHP 7.4-FPM
- ImageMagick 7.1.0-49 beta bundled as an AppImage
- Binwalk 2.3.2
- SQLite database: `/var/db/pilgrimage`
- Web root: `/var/www/pilgrimage.htb`
- Upload output directory: `/var/www/pilgrimage.htb/shrunk/`
- TTP hostname: `pilgrimage.ttp`

## Porting constraints

- Use the actual original ImageMagick AppImage, not a distro ImageMagick replacement.
- Preserve the real upload → image conversion → PNG metadata readback behavior.
- Do not substitute Binwalk with a script or emulate its PFS extractor.
- Preserve the root-owned inotify watcher and the actual `binwalk -e` invocation.
- Do not replace the root chain with a sudo rule, SUID binary, or startup-only one-shot command.
- The recovered database password must authenticate against a real OpenSSH daemon.
- The exposed `.git` must be a real Git repository with the original application commit, not a static listing.
- The original machine has User and Root Flags; do not invent a Web Flag.
- Flags are immutable release artifacts baked into the image. Startup must not generate or rotate them.

## E2E fidelity boundary

- The independent player verifies the plugin route from the public WalkingPath PoC, not the PoC's separate direct `authorized_keys` write mode.
- The PFS traversal depth is adapted to the actual supervisor working directory (`/root`).
- The loaded plugin writes a temporary SSH test key solely to let the independent player verify access to `/root/root.txt`. This is test instrumentation; it does not generate, rotate, or replace either Flag and is not a substitute privilege mechanism.
- The root proof must continue to exercise the actual root-owned inotify watcher, pinned Binwalk 2.3.2, PFS extraction, and Binwalk plugin loading.

## Research references

- https://01xjb.github.io/writeups/hackthebox/linux/easy/pilgrimage/
- https://blog.bahmadany.com/pilgrimage/
- https://github.com/adhikara13/CVE-2022-4510-WalkingPath
- https://github.com/ReFirmLabs/binwalk/tree/v2.3.2
- https://github.com/ch3rv35CTF/pilgrimage
