# Dog Lab — implementation and acceptance plan

Status: native CMS business CI passed; three immutable versioned 0.1.0 Flag seeds and three Challenge documents are integrated. Independent security stage checks passed on the separate branch, but integrated CI and release are not yet complete. This is not a completion or publication record.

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
- [x] Define two branch-only User and Root Challenge objectives with distinct immutable Flag seeds; file locations and privilege requirements are defined. Actual access via the original attack path remains unverified.
- [ ] Validate each active objective in isolated, disposable CI; exact Flag matches current release manifest and bound Challenge. Report stage-based validation separately from full-chain validation.
- [ ] Synchronize Lab README, writeup, Challenge metadata, versioned Flag manifest, catalog/web-curriculum.json, catalog/machine-research.json and applicable coverage/inventory documents using actual evidence.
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

## Security stage integration (PR #157)

The staged branch CI [#46991949747](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991949747) passed Git HTTP exposure, native Backdrop installer Web Flag, SSH User and Bee sudo Root Flag checks. The current integration branch preserves the expanded native article/FAQ business site. Re-run both workflows on its head and distinguish independent stage success from full-chain E2E. The target is still not merged or published to main.

## Integrated branch CI (same source tree)

- [Dog business CI #46992936803](https://github.com/10010100111000/AttackBoxModule/actions/runs/46992936803): **success** — real CMS pages, login, CRUD persistence across restart, assets, manifest check and generated catalog consistency.
- [Dog staged security CI #46992936763](https://github.com/10010100111000/AttackBoxModule/actions/runs/46992936763): **success** — single target build, Git exposure, native CMS module-upload Web Flag, real SSH User Flag, real sudo Bee Root Flag. This is **three individually validated stages**, not an uninterrupted discovery-to-root full-chain run.
- `main` merge and GHCR publication: **not performed**.
