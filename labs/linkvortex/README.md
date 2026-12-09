# LinkVortex

Status: initial source-first research; implementation not yet started.

LinkVortex is a Hack The Box Linux machine selected for a faithful single-machine reconstruction. Its main learning path combines exposed Git metadata, credential discovery, a real Ghost CMS vulnerability (CVE-2023-40028), credential reuse into SSH, and a privileged symlink-handling boundary.

## Current verified facts

- Official HTB machine: https://www.hackthebox.com/machines/linkvortex
- Ghost release identified by public references: 5.58.0.
- Ghost 5.58.0 is within the affected range for CVE-2023-40028; the vendor fixed the issue in 5.59.1.
- Ghost upstream tag `v5.58.0` peels to commit `299cdb4387763f850887275a716153e84793077d`.
- Ghost is MIT licensed; preserve its LICENSE and notices.
- The upstream advisory confirms authenticated symlink upload can lead to arbitrary file disclosure.

See [SOURCE-LOCK.md](SOURCE-LOCK.md) for references, fixed source identity and remaining source-first checks.

## Planned learning scope

- Virtual-host and exposed Git repository discovery.
- Offline Git history/source review and credential discovery.
- Authenticated Ghost CMS file disclosure through the actual vulnerable importer behavior.
- Configuration disclosure and credential reuse to SSH.
- Symlink validation / privileged script boundary and root-stage file access.

The local symlink/TOCTOU stage must be reproduced from the real script logic. It must not be mislabeled as a Web business-logic race.

## Implementation status

- [x] Candidate checked against current main Lab inventory; no existing LinkVortex Lab found.
- [x] Official HTB page and multiple public references located.
- [x] Ghost affected/fixed version range confirmed against vendor advisory.
- [x] Upstream Ghost v5.58.0 tag and peeled commit identified.
- [ ] Recover and pin original exposed Git repository/source history.
- [ ] Inspect original Docker/service layout and lock runtime dependencies.
- [ ] Inspect and reproduce the real Ghost importer vulnerability.
- [ ] Recover and verify the original privileged symlink script.
- [ ] Implement ordinary application behavior and target image.
- [ ] Create versioned Flag manifest and Challenge bindings.
- [ ] Build, health, normal-business, and independent attacker E2E checks.
- [ ] Measure image size, startup time, memory and PID count.

No target Dockerfile, runtime, Challenge, Flag, Worker or platform code has been changed yet.
