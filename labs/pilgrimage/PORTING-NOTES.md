# Pilgrimage — source and behavior lock

Status: merged to main; full Web → User → Root E2E passed on main commit 9098c2360c5494b3057206f10cf5c179cf642e03; GHCR image published successfully as pilgrimage-v1.0.1. E2E evidence: https://github.com/10010100111000/AttackBoxModule/actions/runs/51469818945. Latest image publish evidence: https://github.com/10010100111000/AttackBoxModule/actions/runs/51470992350
Target: HTB Pilgrimage (Linux, Easy, released 2023-06-24)
Branch: lab/htb-pilgrimage (implementation integrated into main)
Release manifest: labs/pilgrimage/flags/releases/0.1.0.json
Challenge: challenges/pilgrimage/Pilgrimage.md
GHCR publication: complete. Current image: ghcr.io/10010100111000/attackbox-labs:pilgrimage-v1.0.1; immutable tag: ghcr.io/10010100111000/attackbox-labs:pilgrimage-sha-a67823f7d5c7; digest: sha256:d4627abbc137e0c62644a1f6be1e055a0a5aa0e94c4d72ae0f03014d43f28cee; release commit: a67823f7d5c79438fa7658f64ac246899cd40041. Previous image v1.0.0 remains in published_image_history with its original digest.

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
5. Binwalk 2.3.2 contains CVE-2022-4510 in the PFS extractor. A crafted PFS entry can traverse outside the extraction directory. The public WalkingPath PoC exposes both a direct SSH-key write mode and a Binwalk-plugin/command mode. The TTP E2E deliberately validates the plugin mode: the PFS entry writes binwalk.py into root's Binwalk plugin directory; the root-owned watcher invokes the real Binwalk extractor, and the loaded plugin installs a temporary test SSH key so the independent player can verify the Root Flag. That test key is E2E instrumentation, not a baked Flag or a substitute privilege mechanism.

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
6. Confirm the PFS payload reaches root's Binwalk plugin directory through the real vulnerable extractor, the root-loaded plugin installs the temporary E2E key, and the independent player obtains a root SSH session.
7. Confirm User and Root Flags are readable only at their intended privilege levels.
8. Run the full chain against one fresh target container and verify health after restart.

## Research references

- https://01xjb.github.io/writeups/hackthebox/linux/easy/pilgrimage/
- https://blog.bahmadany.com/pilgrimage/
- https://github.com/adhikara13/CVE-2022-4510-WalkingPath
- https://github.com/ReFirmLabs/binwalk/tree/v2.3.2
- https://github.com/ch3rv35CTF/pilgrimage

This document records the porting contract and final validation. The dedicated independent-player E2E verified the complete Web → User → Root chain and a clean target restart. GHCR publication is complete as pilgrimage-v1.0.1; the immutable tag and digest are recorded at the top of this document.


## Implementation retrospective (2026-12-24)

The first implementation passes were not reliable because several failures came from the port and test harness rather than from the target vulnerabilities. The fixes below are now recorded to prevent repeating the same guess-and-patch cycle.

| Symptom | Actual cause | Corrective action / regression guard |
|---|---|---|
| Debian 11 package installation failed | Bullseye moved to the Debian archive and its metadata is no longer current | Use the archived Bullseye indexes with Acquire::Check-Valid-Until=false; keep the base distribution aligned with the target. |
| Original ImageMagick AppImage failed at runtime | The container lacked AppImage runtime libraries, including HarfBuzz and FriBidi | Install the required runtime libraries and make the extracted AppImage dependency check fail on unresolved ldd entries. Keep the original AppImage; do not replace it with distro ImageMagick. |
| PHP upload was rejected before conversion | The original Bulletproof library calls exif_imagetype(); the first image omitted PHP EXIF | Install php7.4-exif and verify EXIF in the PHP-FPM SAPI, not only the CLI SAPI. |
| EXIF build check failed despite the extension being loaded | The FPM information string used different letter casing | Make the output assertion case-insensitive. This was a test assertion defect, not a missing runtime dependency. |
| Upload paths disappeared after hostname adaptation | A global pilgrimage.htb replacement changed both the public URL and the filesystem root | Rewrite only the public redirect URL to pilgrimage.ttp; preserve /var/www/pilgrimage.htb on disk. |
| Upload failure gave no actionable evidence | The original page returned a generic failure redirect | Add server-log-only diagnostics for Bulletproof rejection; keep the player-facing response unchanged. |
| ImageMagick output parser could not recover SQLite | The test assumed the wrong PNG chunk type/compression layout and initially used an unrealistic tiny input image | Match the public 100x100 RGB PoC input; parse both tEXt and zTXt, honor the zTXt compression-method byte, decode the Raw Profile header, then verify the SQLite signature. |
| Root watcher did not start or could not process Emily's file | The watcher script was not executable and the watched directory did not grant Emily the required write access | Make the root watcher executable; use www-data:emily ownership with setgid on shrunk/; healthcheck verifies both the watcher and inotifywait. |
| Watcher diagnostics referenced unavailable utilities | The first port assumed utility paths not present in the target image | Use Bash string/array operations and printf; retain the actual root-owned inotifywait and binwalk -e process. |
| Root PFS proof did not reach the intended plugin path | The test PFS header was initially longer than the upstream header, then used a traversal depth copied from a different working-directory layout | Match the upstream PFS header structure exactly. The container starts the watcher with directory=/root, so the E2E plugin payload uses the path depth verified against this layout. |
| Root SSH check failed with Too many authentication failures | The GitHub runner's SSH agent offered unrelated identities before the generated test key | Add IdentitiesOnly=yes; use the explicit per-run key for root verification. |

### Root-chain fidelity boundary

The E2E root proof is intentionally explicit about what is original and what is test-only:

- Original vulnerable components and execution path remain in use: root-owned inotify watcher, Binwalk 2.3.2, PFS extraction, and Binwalk plugin loading.
- The E2E payload uses the plugin route from the public WalkingPath PoC. Its traversal depth is adapted to the supervisor working directory (/root).
- The plugin writes a temporary SSH test key solely so the independent player can read and compare /root/root.txt. It does not generate, rotate, or replace either Flag.
- The public PoC's direct authorized_keys mode and the TTP E2E's plugin mode are different payload variants; do not describe the latter as a direct PFS write to authorized_keys.

### CI isolation and release boundary

- pilgrimage-e2e.yml is push-only for lab/htb-pilgrimage and main, plus explicit workflow_dispatch. The broad pull_request trigger has been removed: another contributor's PR touching the same paths must not start this dedicated 40-minute chain.
- Runtime paths, release Flags, tests, and the workflow itself are the only automatic path filters. Challenge prose and documentation edits do not start the full exploit E2E.
- The shared lab-images.yml remains a repository-wide planner, but a Lab Dockerfile/config change selects only that Lab. Catalog edits select only entries newly added or transitioned to unpublished; unrelated catalog metadata edits do not fan out into every unpublished image. A direct change to the global migration script or image workflow intentionally validates all unpublished images.
- workflow-lint.yml remains repository-wide by design: it runs the Web workflow-reference validator, the CI-isolation validator, and actionlint across the workflow directory with ShellCheck/Pyflakes disabled. It is a lightweight global policy check, not a Lab exploit E2E; do not narrow it to one Lab.
- GHCR publication remains main-only through the shared lab-images.yml workflow. The dedicated E2E workflow does not publish images.
- The implementation branch was synchronized with main before the final documentation snapshot. Later main-only release and catalog-record commits are documented below. The current main integration and published image state are recorded at the top and in the Final release section.


## Final release and shared CI regression follow-up (2026-12-24)

- Main integration commit: 9098c2360c5494b3057206f10cf5c179cf642e03.
- Main Web → User → Root E2E passed, including Flag/Manifest/Challenge consistency and post-exploitation restart health: https://github.com/10010100111000/AttackBoxModule/actions/runs/51469818945.
- First GHCR release: pilgrimage-v1.0.0, immutable tag pilgrimage-sha-82851a89a162, digest sha256:cae0d35eb4ff2dd51891db51e9349d9b6973c2e64d72f5d7bdc2c332949a028e. Evidence: https://github.com/10010100111000/AttackBoxModule/actions/runs/51470227896.
- A docs-only update to PORTING-NOTES.md was initially misclassified as an image input and caused a redundant v1.0.1 build. Current published version is pilgrimage-v1.0.1, immutable tag pilgrimage-sha-a67823f7d5c7, digest sha256:d4627abbc137e0c62644a1f6be1e055a0a5aa0e94c4d72ae0f03014d43f28cee. Evidence: https://github.com/10010100111000/AttackBoxModule/actions/runs/51470992350. v1.0.0 remains in published_image_history.
- The shared planner now ignores all Markdown files inside Lab directories. A docs-only follow-up on commit ccd582c4968d8aca585e83d5a66bedd868b44cdd selected no Lab builds; both build and record-release were skipped in Actions run 51471601434.
- The initial main release attempt selected Pilgrimage but skipped the build because the optional migrate-legacy dependency was skipped and the build job inherited the default success() condition. The build condition now explicitly uses always() with needs.plan.result == 'success' and has_labs == 'true'; validate_ci_isolation.rb enforces it.
- Corrected publication completed in Actions run 51470227896. The image build, main startup/health check, both GHCR tags, release artifact, and Catalog metadata write all succeeded.
- Workflow Lint passed after the build-condition and Markdown planner guards: https://github.com/10010100111000/AttackBoxModule/actions/runs/51471395045. The later catalog/docs consistency check passed: https://github.com/10010100111000/AttackBoxModule/actions/runs/51471601457.

### Branch synchronization snapshot

- Pilgrimage implementation merged to main in commit 9098c2360c5494b3057206f10cf5c179cf642e03.
- Shared image build-condition fix committed as 82851a89a162e2093a0e71624201e698d30b4641; Markdown documentation exclusion fix committed as 698b89e156d88b86dbda1ed9a904f19495a7e01b.
- At the start of this final record update, main and lab/htb-pilgrimage were identical at 49dd5f1445320d63a8ab3a98bc7723ab388481da; comparison showed zero unique commits on either side. This documentation-only commit is then fast-forwarded back to the lab branch.
- The final fast-forward push passed Workflow Lint and Web Curriculum consistency (runs 51471987585 and 51471987589).
- The docs-only release-record update selected no Lab builds; plan output was empty and both build and record-release were skipped in run 51472089546.
- GHCR publication is complete. Current image is pilgrimage-v1.0.1; v1.0.0 remains in published history. No PR was created.
