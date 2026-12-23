# Pilgrimage — source and behavior lock

Status: research / implementation not yet validated
Target: HTB Pilgrimage (Linux, Easy, released 2023-06-24)
Branch: lab/htb-pilgrimage

## Confirmed original attack path

1. Exposed `/.git/` on the HTTP site. The original repository contains the PHP application and a bundled ImageMagick executable.
2. The upload handler accepts PNG/JPEG, stores uploads below the web application's temporary directory, and invokes the bundled ImageMagick executable to resize the image to 50%.
3. The bundled executable reports ImageMagick 7.1.0-49 beta (Q16-HDRI x86_64, build identifier c243c9281, 2022-09-11). CVE-2022-44268 is used for arbitrary file read by embedding file contents in the processed image metadata.
4. The file read targets the SQLite database at `/var/db/pilgrimage`. The database contains the `emily` account credential; the original machine reuses it for SSH.
5. Root runs `/usr/sbin/malwarescan.sh`, which watches the web application's `shrunk` directory with inotify and invokes `/usr/local/bin/binwalk -e` on newly created files.
6. The original Binwalk version is 2.3.2. CVE-2022-4510 in the PFS extraction plugin is the intended root path. The upload directory is writable by the foothold account and watched by the root process.

## Source-confirmed service footprint

- Debian 11
- OpenSSH 8.4p1 (Debian 5+deb11u1)
- nginx 1.18.0
- ImageMagick 7.1.0-49 beta bundled as an application binary
- Binwalk 2.3.2 at `/usr/local/bin/binwalk`
- SQLite database: `/var/db/pilgrimage`
- Web root: `/var/www/pilgrimage.htb`
- Upload output directory: `/var/www/pilgrimage.htb/shrunk/`

## Porting constraints

- Do not substitute distro ImageMagick or Binwalk versions without proving the vulnerable behavior.
- Do not replace the root watcher with a direct sudo rule, SUID binary, or a startup-only one-shot command.
- Do not add a synthetic SSH shortcut. The recovered database credential must authenticate against the actual OpenSSH service.
- Preserve the real file upload -> image conversion -> metadata readback chain.
- Keep the PFS extraction path traversal behavior in the actual Binwalk 2.3.2 PFS plugin. A scripted reverse shell or a custom imitation is not equivalent.
- The web source disclosure must expose a real Git repository, not a static directory listing pretending to be Git.
- No flag values are committed until the release flag manifest and attack tests are generated and checked together.

## Implementation gates

1. Pin Debian 11 package sources and record actual package versions in CI.
2. Obtain/build the exact ImageMagick revision and verify `magick -version` plus CVE-2022-44268 end-to-end.
3. Install and pin Binwalk 2.3.2 and verify CVE-2022-4510 through the real PFS extractor under the root watcher.
4. Verify permissions, ownership, watcher startup, and file event handling from an unprivileged SSH session.
5. Run one full-chain E2E against a freshly built image; verify Web read, SSH login as emily, User Flag, and Root Flag.
6. Only after those gates pass, add the final challenge content, catalog entry, image release metadata, and dedicated CI workflow.

## Research references

- https://01xjb.github.io/writeups/hackthebox/linux/easy/pilgrimage/
- https://blog.bahmadany.com/pilgrimage/
- https://zhenkai.dev/HTB-Pilgrimage
- https://www.youtube.com/watch?v=aaUlHicClrI

This document is a porting contract, not proof that the target has been reproduced or that any exploit currently works.
