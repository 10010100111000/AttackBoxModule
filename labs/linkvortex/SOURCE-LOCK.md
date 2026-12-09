# LinkVortex source lock

## Identity

- Platform: Hack The Box
- Machine: LinkVortex (Linux, Easy)
- Slug: `linkvortex`
- Official machine page: https://www.hackthebox.com/machines/linkvortex
- Primary public reference: https://0xdf.gitlab.io/2025/04/12/htb-linkvortex.html
- Additional independent reference: https://dasian.github.io/posts/HTB-linkvortex/
- IppSec walkthrough: https://www.youtube.com/watch?v=SoPIw2flzFQ

## Confirmed upstream component

- Product: Ghost CMS
- Upstream: https://github.com/TryGhost/Ghost
- Release tag: `v5.58.0`
- Annotated tag object: `95c8cd18cb03afb956fadc9f3346ae6fae3db80d`
- Peeled commit: `299cdb4387763f850887275a716153e84793077d`
- License at that tag: MIT (retain upstream copyright and license).
- Relevant vulnerability: CVE-2023-40028 / GHSA-9c9v-w225-v5rg.
- Affected Ghost versions: before 5.59.1; fixed in 5.59.1.
- Vendor advisory: https://github.com/TryGhost/Ghost/security/advisories/GHSA-9c9v-w225-v5rg
- Fix commit: https://github.com/TryGhost/Ghost/commit/690fbf3f7302ff3f77159c0795928bdd20f41205

The vendor advisory confirms authenticated symlink upload can disclose arbitrary files from the host operating system. LinkVortex public references identify the target as Ghost 5.58.0. The original machine's application/container layout and all ancillary versions still require source-level inspection before implementation claims are made.

## Original machine behavior to reproduce

1. Discover the development virtual host and its exposed Git metadata.
2. Recover the original application credential from the recovered repository history.
3. Authenticate to the real Ghost CMS 5.58.0 instance.
4. Exercise the real CVE-2023-40028 symlink-upload arbitrary-file-read behavior.
5. Read the Ghost production configuration and recover the host user's credential.
6. Obtain the ordinary SSH user foothold.
7. Reproduce the real privileged symlink-cleanup script boundary and its symlink validation/read flaw to obtain the root-stage objective.

Do not simplify the CVE into a mock file-read API. Do not replace the actual privileged script with a hard-coded flag response. The root-stage mechanism must be source-reviewed and independently exercised through the player's available shell.

## Outstanding source-first checks

- Recover the exact original Git repository/source tree and identify its commit history, including the exposed Git artifacts and test credential origin.
- Inspect the exact upstream Ghost Docker image/build definition and runtime dependency closure for 5.58.0; pin image digest or reproducible source build.
- Inspect the Ghost 5.58.0 importer implementation and vendor fix to ensure the reproduced symlink behavior is genuine.
- Recover the original `clean_symlink.sh` and prove its argument parsing, environment handling, symlink checks and TOCTOU behavior from source. Preserve the original mechanism, not just one writeup's shortcut.
- Confirm all system service versions, user identity, SSH behavior and required OS packages.
- Verify licensing for every reused component and asset.

## Fidelity boundaries

This is an evidence-based reconstruction, not a claim that the original VM disk image or all host packages have been recovered. Any unavailable original source or version must be disclosed in the Lab README. Do not claim an exact original version without evidence.
