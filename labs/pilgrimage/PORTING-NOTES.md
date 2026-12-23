# Pilgrimage — source and behavior lock

Status: full Web → User → Root Docker E2E, Challenge/Manifest consistency checks, and post-exploitation restart health passed. Evidence: https://github.com/10010100111000/AttackBoxModule/actions/runs/51451250071
Target: HTB Pilgrimage (Linux, Easy, released 2023-06-24)
Branch: lab/htb-pilgrimage
Release manifest: labs/pilgrimage/flags/releases/0.1.0.json
Challenge: challenges/pilgrimage/Pilgrimage.md
GHCR publication: pending; the repository's standard lab-images workflow publishes only after a push to main. No merge or publication has been performed.

## Source provenance

- Public mirror of the exposed original application repository: https://github.com/ch3rv35CTF/pilgrimage
- Original application commit: e1a40beebc7035212efdcb15476f9c994e3634a7
- The repository contains the original PHP pages, Bulletproof upload library, vendor assets and the 27,555,008-byte ImageMagick AppImage.
- Original ImageMagick output: ImageMagick 7.1.0-49 beta Q16-HDRI x86_64, build c243c9281:20220911.
- The TTP build preserves the original source commit in exposed Git history, adapts only the public result URL hostname to pilgrimage.ttp while preserving the original on-disk /var/www/pilgrimage.htb paths, and adds a server-log-only message when Bulletproof rejects an upload; the player-facing response and exploit path are unchanged.
- Binwalk 2.3.2 source is pinned to commit 0499019337796d69d37939a2e0e8b8d5a055ed21 (tag v2.3.2).

## Original attack path

1. The web root exposes a real Git repository. The original index.php accepts PNG/JPEG uploads and invokes the bundled magick convert binary to resize them to 50%.
2. ImageMagick 7.1.0-49 beta is vulnerable to CVE-2022-44268. A PNG tEXt chunk with keyword profile makes the image processor read a local file and preserve its bytes in a Raw profile type exif PNG metadata chunk. The output is downloadable.
3. The SQLite database is /var/db/pilgrimage. Its users table stores Emily's password in plaintext; that credential is reused for SSH.
4. Root runs /usr/sbin/malwarescan.sh. It watches /var/www/pilgrimage.htb/shrunk/ for newly created files and invokes /usr/local/bin/binwalk -e against them.
5. Binwalk 2.3.2 contains CVE-2022-4510 in the PFS extractor. A crafted PFS entry can traverse outside the extraction directory. The public WalkingPath proof of concept writes a root SSH authorized_keys entry through this path.

## Source-confirmed service footprint

- Debian 11
- OpenSSH 8.4p1 (Debian 5+deb11u1)
- nginx 1.18.0
- PHP 7.4-FPM
- ImageMagick 7.1.0-49 beta bundled as an AppImage
- Binwalk 2.3.2
- SQLite database: /var/db/pilgrimage
- Web root: /var/www/pilgrimage.htb
- Upload output directory: /var/www/pilgrimage.htb/shrunk/
- TTP hostname: pilgrimage.ttp

## Porting constraints

- Use the actual original ImageMagick AppImage, not a distro ImageMagick replacement.
- Preserve the real upload -> image conversion -> PNG metadata readback behavior.
- Do not substitute Binwalk with a script or emulate its PFS extractor.
- Preserve the root-owned inotify watcher and the actual binwalk -e invocation.
- Do not replace the root chain with a sudo rule, SUID binary or startup-only one-shot command.
- The recovered database password must authenticate against a real OpenSSH daemon.
- The exposed .git must be a real Git repository with the original application commit, not a static listing.
- The original machine has User and Root Flags; do not invent a Web Flag.
- Flags are generated as immutable release artifacts and baked into the image. Startup must not generate or rotate them.

## Validation gates

1. Confirm the original AppImage executes without FUSE in the container and reports the exact version.
2. Confirm PHP upload and actual image resize work through Nginx/PHP-FPM.
3. Confirm CVE-2022-44268 returns the live SQLite database, not a synthetic file.
4. Confirm the recovered credential logs in to the actual SSH service as Emily.
5. Confirm the root watcher starts, sees a file created by Emily in shrunk/, and runs the pinned Binwalk 2.3.2.
6. Confirm the PFS payload installs the test SSH key through the real vulnerable extractor and grants a root SSH session.
7. Confirm User and Root Flags are readable only at their intended privilege levels.
8. Run the full chain against one fresh target container and verify health after restart.

## Research references

- https://01xjb.github.io/writeups/hackthebox/linux/easy/pilgrimage/
- https://blog.bahmadany.com/pilgrimage/
- https://github.com/adhikara13/CVE-2022-4510-WalkingPath
- https://github.com/ReFirmLabs/binwalk/tree/v2.3.2
- https://github.com/ch3rv35CTF/pilgrimage

This document records the porting contract. The dedicated independent player E2E has verified the complete Web → User → Root chain and a clean target restart; GHCR publication remains pending.
