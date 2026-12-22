# LinkVortex source lock

## Identity

- Platform: Hack The Box
- Machine: LinkVortex (Linux, Easy; retired)
- Slug: linkvortex
- Official page: https://www.hackthebox.com/machines/linkvortex
- Primary technical reference: https://0xdf.gitlab.io/2025/04/12/htb-linkvortex.html
- Independent references: https://lfgberg.org/2025/04/17/htb/LinkVortex/ and https://dasian.github.io/posts/HTB-linkvortex/
- Upstream application: https://github.com/TryGhost/Ghost
- Upstream release: Ghost v5.58.0, peeled source commit 299cdb4387763f850887275a716153e84793077d
- Official image: ghost:5.58, linux/amd64 digest sha256:0cb5c22842155049db63ef38a755a0454d313f6e318a55a01097ac44da55299c
- Vulnerable ZIP dependency in the release: @tryghost/zip 1.1.34.
- Vendor advisory: https://github.com/TryGhost/Ghost/security/advisories/GHSA-9c9v-w225-v5rg
- Vendor fix: https://github.com/TryGhost/Ghost/commit/690fbf3f7302ff3f77159c0795928bdd20f41205 (updates the ZIP dependency and rejects symlink entries).
- License: MIT; preserve upstream copyright and license.

## Original environment evidence

- Public service fingerprint: Apache HTTP Server and OpenSSH 8.9p1 Ubuntu 3ubuntu0.10.
- Host banner: Ubuntu 22.04.5.
- Main application: Ghost 5.58.0, BitByBit Hardware blog.
- Development vhost: a separate "Launching Soon" page with an exposed Git metadata directory.
- The exposed repository is a Ghost v5.58.0 checkout. Its staged changes include Dockerfile.ghost and a modified authentication regression-test password fixture.
- The exposed staged authentication test changes the Ghost owner password to `OctopiFociPilfer45`; the reconstructed owner is `admin@linkvortex.ttp`.
- The live Ghost production configuration uses the SMTP identity `bob@linkvortex.ttp` with password `fibber-talented-worth`; the same password is reused by local account `bob` for SSH.
- The original Ghost production configuration uses `http://localhost:2368`, Google SMTP service, the machine's own hostname on port 587, and the SMTP credential. The reconstruction changes the hostname suffix to `.ttp`.
- The original sudo-authorized cleanup script and its environment/argument boundary are retained as the Root-stage implementation reference.
- Original Bob home directory mode is 0750; `.cache` is 0700 and `.bash_history` is a symlink to `/dev/null`.
- The original User Flag file is owned by `root:bob` with mode 0640.
- Ubuntu's `fs.protected_symlinks=1` is part of the intended double-symlink path; the nested link resides in Bob-owned, non-sticky `/home/bob/.cache`.
- The original database server version was not established by the reviewed evidence.

## Reconstruction decisions

- One Ubuntu 22.04 Docker target combines the Ghost runtime, MySQL, Apache and OpenSSH while keeping the database bound to loopback.
- The Ghost runtime is copied from the digest-pinned official Ghost 5.58 image. The source repository exposed on the development vhost is cloned at the exact upstream v5.58.0 commit and contains the two evidenced staged changes.
- The main vhost is the default HTTP site and remains reachable by target IP. The development vhost uses the TryToPwn domain convention dev.linkvortex.ttp; the main domain is linkvortex.ttp.
- The live production config is reconstructed from independent public evidence, retaining the original localhost Ghost URL and SMTP credential relationship. The implementation adds a local MySQL connection for the single-container model and routes only the first-boot setup mail to an internal sink.
- The original VM disk image, original database package version and byte-identical original blog content are unavailable. The seeded blog articles are reconstruction content, not claimed to be exact copies.
- Root SSH host keys are generated on first boot and persist with the target container. The User and Root Flags are TryToPwn release values, not retired HTB Flag values.
- No container escape, host access, mock file-read endpoint or artificial player-facing service is included.

## Acceptance status

The implementation branch is lab/htb-linkvortex-rebuild-20261222. CI 51031399307 independently verifies the complete external player path: authenticated Ghost 5.58.0 CVE-2023-40028 ZIP-symlink read of the production configuration, recovery of the SMTP credential, Bob SSH and exact User Flag, original Bob filesystem modes, the original sudo cleanup script with Ubuntu protected_symlinks=1, double-symlink disclosure of the root SSH private key, Root SSH and exact Root Flag. The same run verifies Ghost normal business, both vhosts, exposed Git metadata, desktop Chromium, restart persistence and Manifest consistency. Full-chain runtime acceptance is complete; formal Challenges are authored and final curriculum validation remains. A passing image healthcheck alone is not full player-path evidence.
