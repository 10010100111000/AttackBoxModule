# Dog Lab — implementation and acceptance plan

Status: native CMS and three versioned 0.1.0 stage Flags/Challenge files implemented in PR #157; Git, SSH and Bee security-stage CI running. Unmerged, not published. This is not completion evidence.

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
| Authenticated content editing | Create/edit an ordinary test article and verify persistence after a fresh request | Existing article edit passed; new article creation added to CI in commit `0ca2031`, pending evidence |
| Account/logout | Session ends and restricted views require authentication again | Passed in business CI |
| Links and assets | Check representative navigation; unsupported decorative links do not pretend to work | Article/About links tested; full asset/link audit pending |

Use test-only accounts and disposable content in isolated CI. Restore or discard test state. Retain the genuine application's default features; do not add arbitrary unrelated subsystems.

## Delivery gates

- [x] Pin upstream commit `6c95358d78f1eae7edb2956134b45ab43b8afd59`; Debian 12 slim, native Apache/PHP and MariaDB. Original OS/package versions differ.
- [x] Implement single-container CMS baseline, local database socket, HTTP healthcheck and loopback-only CI port.
- [x] Validate representative native CMS business flows in clean target (run 46989631167). Full asset audit remains pending.
- [x] Define three distinct Challenge objectives (Web, User, Root), immutable 0.1.0 Flag seeds and stage prerequisites; validation pending.
- [ ] Validate each active objective in isolated, disposable CI; exact Flag matches current release manifest and bound Challenge. Report stage-based validation separately from full-chain validation.
- [ ] Synchronize Lab README, writeup, Challenge metadata, versioned Flag manifest, catalog/web-curriculum.json, catalog/machine-research.json and applicable coverage/inventory documents using actual evidence.
- [ ] Record build size, startup time, resource measurements and CI links.
- [ ] Merge only when all active objectives and normal application checks have passed; verify main image publication separately.

No Worker changes or public exposure. Do not record unimplemented stages or tests as passed.

## CI evidence (baseline, not Flag E2E)

- [46989362422](https://github.com/10010100111000/AttackBoxModule/actions/runs/46989362422): build and startup passed; native edit persistence assertion failed. Image reported 149715598 bytes; PHP 8.2.36, MariaDB 10.11.19 in build logs.
- [46989428684](https://github.com/10010100111000/AttackBoxModule/actions/runs/46989428684): build and startup passed; anonymous search returned HTTP 403. Corrected with native CMS role permissions. Edit test now explicitly submits Save and resolves the updated article link. Both corrections require fresh CI evidence.
- No Flag E2E, release, or main merge has been completed.

- [46989631167](https://github.com/10010100111000/AttackBoxModule/actions/runs/46989631167): successful build, startup, native HTTP business flows, image measurement and cleanup at commit `11598571344193fcacfaaa7b5a91e0ac0b0962c7`. This is business acceptance only.

- [46990532338](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990532338): expanded native content creation and route checks, pending CI result when this note was written. No Flag-chain conclusion is implied.

## Current implementation handoff

- PR #157 contains the versioned three-Flag image, CMS historical Git metadata, real CMS administrator, Linux SSH account, real Bee sudo boundary, three Challenge files and operator writeup. It targets `lab/dog` to avoid overwriting concurrent changes on that branch.
- The original Backdrop `.htaccess` denies hidden Git directories; this branch inserts a narrowly scoped exception only for `/.git/` to reproduce the intentional original exposure. The staged CI must confirm Git HEAD can actually be retrieved over HTTP.
- `dog-business.yml` checks normal CMS browsing, search, login and real create/edit flows; `dog-stages.yml` checks build, Git disclosure, Flag sync and stage-specific Linux access. Do not claim full-chain E2E or native module upload verification from only these checks.
- Before main merge, review PR conflicts, run both CI jobs against the integrated head, complete actual CMS module installer/Web Flag stage verification, and regenerate the canonical coverage document. No Worker scope.
