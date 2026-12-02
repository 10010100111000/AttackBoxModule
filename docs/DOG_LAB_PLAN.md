# Dog Lab — implementation and acceptance plan

Status: native CMS business CI passed; two immutable 0.1.0 Flag seeds and a branch-only integrated Challenge have been created. PR #157 staged Web/User/Root security acceptance passed; the current combined commit and complete external chain remain unverified. This is not a completion or publication record.

## Source and fidelity

- Original reference: https://0xdf.gitlab.io/2025/07/12/htb-dog.html (retired HTB Linux Easy machine).
- Full upstream application: https://github.com/backdrop/backdrop/releases/tag/1.27.1 ; original version confirmed by the reference. Preserve upstream code, templates, native routes and license notices.
- License: GPL-2.0-or-later, https://backdropcms.org/license. Confirm distribution obligations before publishing.
- Original observed stack: Apache 2.4.41 (Ubuntu), PHP, Backdrop CMS 1.27.1. Database version, PHP patch, exact theme and original private site assets remain unconfirmed; do not claim exact reproduction of those details.
- Use native CMS installation and content management. Reconstruct the pet-blog content using original or licensed assets. Do not introduce a substitute CMS or attack-only mock routes.

## Ordinary application acceptance

| Feature | Required evidence | State |
|---|---|---|
| Public homepage and navigation | Real rendered CMS pages with coherent pet-blog content | Passed in business CI |
| Article listing and detail | Multiple stored articles, native detail routes | Passed in business CI |
| About page | Real CMS content and site-consistent navigation | Passed in business CI |
| Search | Known seeded article found; unmatched query returns meaningful empty state | Passed in business CI |
| Login and password-reset UI | Native forms; correct and incorrect input behavior | Login success/rejection and reset form rendering passed; reset mail delivery untested |
| Authenticated content editing | Create/edit an ordinary test article and verify persistence after a fresh request | Native article creation, editing and fresh-request persistence passed ([CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990532338)); restart persistence passed ([CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991018371)) |
| Account/logout | Session ends and restricted views require authentication again | Passed in business CI |
| Links and assets | Check representative navigation; unsupported decorative links do not pretend to work | Representative public routes and native same-origin stylesheet/script/image requests passed ([CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990869337)); an exhaustive link crawl is not claimed |

Use test-only accounts and disposable content in isolated CI. Restore or discard test state. Retain the genuine application's default features; do not add arbitrary unrelated subsystems.

## Delivery gates

- [x] Pin upstream commit `6c95358d78f1eae7edb2956134b45ab43b8afd59`; Debian 12 slim, native Apache/PHP and MariaDB. Original OS/package versions differ.
- [x] Implement single-container CMS baseline, local database socket, HTTP healthcheck and loopback-only CI port.
- [x] Validate representative native CMS business flows in clean target (run 46989631167). Full asset audit remains pending.
- [x] Define three branch-only Web, User and Root Challenge objectives with distinct immutable Flag seeds; file locations and privilege requirements are defined. Native module installation, SSH and Bee stages passed PR #157 CI; complete unauthenticated discovery and final integrated branch validation remain outstanding.
- [x] Independent UID 65534 network client read live historical Git objects, recovered a valid CMS credential, installed a real Backdrop module for Web Flag, connected by SSH for User Flag, and used native sudo Bee for Root Flag. All matched manifest and Challenge answers (CI 46993663461). This is staged acceptance, not a continuously interactive manual session.
- [ ] Lab README, writeup, three Challenge documents, versioned manifest, catalog JSON and generated coverage/inventory updated. The new CI catalog validation must pass before checking this gate.
- [x] Record build/image size and steady-state runtime memory/PIDs: **149824760 bytes**, **134.9 MiB**, **25 PIDs** (CI 46991252121). Startup health passed; precise startup duration not benchmarked.
- [ ] Merge only when all active objectives and normal application checks have passed; verify main image publication separately.

No Worker changes or public exposure. Do not record unimplemented stages or tests as passed.

## CI evidence (baseline, not Flag E2E)

- [46989362422](https://github.com/10010100111000/AttackBoxModule/actions/runs/46989362422): build and startup passed; native edit persistence assertion failed. Image reported 149715598 bytes; PHP 8.2.36, MariaDB 10.11.19 in build logs.
- [46989428684](https://github.com/10010100111000/AttackBoxModule/actions/runs/46989428684): build and startup passed; anonymous search returned HTTP 403. Corrected with native CMS role permissions. Edit test now explicitly submits Save and resolves the updated article link. Both corrections require fresh CI evidence.
- No Flag E2E, release, or main merge has been completed.

- [46989631167](https://github.com/10010100111000/AttackBoxModule/actions/runs/46989631167): successful build, startup, native HTTP business flows, image measurement and cleanup at commit `11598571344193fcacfaaa7b5a91e0ac0b0962c7`. This is business acceptance only.

- [46990532338](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990532338): successful native content creation and route checks.
- [46990869337](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990869337): native CSS/JS and image response audit passed.
- [46991018371](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991018371): new article survived a target-container restart, business flows passed; 149815626-byte image, 134.8 MiB, 25 PIDs.
- [46991252121](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991252121): immutable manifest = baked User/Root seeds = two Challenge answers; shell checks demonstrate Web and ordinary user cannot directly read more privileged Flag files. This is **permission/consistency acceptance only**, not network E2E. Image 149824760 bytes, 134.9 MiB, 25 PIDs.
- [46991424105](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991424105): **success** — catalog/schema/generated coverage consistent, immutable seeds/Challenge answers matched, User/Root file permission isolation passed, native CMS business and restart-persistence checks passed. No independent Flag attack-path E2E.

## Blocking functional gap

The production Dog player path is **not available** just because the versioned Flag files exist: currently there is no original Web-disclosure/credential discovery, no authenticated native CMS foothold verified for the learner, no configured SSH access, and no Bee sudo privilege transition. The stand-alone Docker business image alone cannot satisfy the two Challenge objectives. **Do not merge into main or publish.**

## Security stage acceptance before integration

- [CI #46991949747](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991949747) succeeded on `lab/dog-security-stages`: public HTTP Git metadata discovery, native Backdrop administrator module upload revealing the Web Flag, real SSH reading the User Flag, and sudo Bee reading Root. Three stage answers matched the immutable 0.1.0 manifest.
- This CI was not a full external unauthenticated recon-to-root run, nor evidence that the current merged code passed. The next branch run must repeat both native business and security tests, including the newly seeded FAQ/Community routes and article persistence.
- Do not mark `e2e_ci_status=passed` or merge main based solely on older branch outcomes; build evidence should reference the eventual integrated head SHA.

## Final stage evidence and release block

- [Dog stage CI #46993663461](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993663461): **success**, commit `159ff389321a9c1ca596d05e618c7d7b49ae2c53`. The independent client reconstructed real Git objects from HTTP, recovered the CMS account and password, executed the genuine CMS module-install Web stage, then read User/Root Flags over OpenSSH and native Bee sudo. No Docker socket or target file mounts were given to that unprivileged stage client.
- [Dog business CI #46993215824](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993215824): **success** for native Backdrop normal workflows including FAQ/community, article persistence and restart.
- The Linux username for the SSH stage is supplied at the documented prerequisite, so no uninterrupted initial-recon-to-root session is claimed.
- Main merge and GHCR publication remain unchecked until the revised catalog and current PR checks are green.
