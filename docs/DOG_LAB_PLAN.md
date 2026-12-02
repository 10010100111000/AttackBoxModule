# Dog Lab — implementation and acceptance plan

Status: native CMS baseline implemented; acceptance incomplete. No active Challenge or Flag release yet. This document is not a completion or publication record.

## Source and fidelity

- Original reference: https://0xdf.gitlab.io/2025/07/12/htb-dog.html (retired HTB Linux Easy machine).
- Full upstream application: https://github.com/backdrop/backdrop/releases/tag/1.27.1 ; original version confirmed by the reference. Preserve upstream code, templates, native routes and license notices.
- License: GPL-2.0-or-later, https://backdropcms.org/license. Confirm distribution obligations before publishing.
- Original observed stack: Apache 2.4.41 (Ubuntu), PHP, Backdrop CMS 1.27.1. Database version, PHP patch, exact theme and original private site assets remain unconfirmed; do not claim exact reproduction of those details.
- Use native CMS installation and content management. Reconstruct the pet-blog content using original or licensed assets. Do not introduce a substitute CMS or attack-only mock routes.

## Ordinary application acceptance

| Feature | Required evidence | State |
|---|---|---|
| Public homepage and navigation | Real rendered CMS pages with coherent pet-blog content | Pending |
| Article listing and detail | Multiple stored articles, native detail routes | Pending |
| About page | Real CMS content and site-consistent navigation | Pending |
| Search | Known seeded article found; unmatched query returns meaningful empty state | Pending |
| Login and password-reset UI | Native forms; correct and incorrect input behavior | Pending |
| Authenticated content editing | Create/edit an ordinary test article and verify persistence after a fresh request | Pending |
| Account/logout | Session ends and restricted views require authentication again | Pending |
| Links and assets | Check representative navigation; unsupported decorative links do not pretend to work | Pending |

Use test-only accounts and disposable content in isolated CI. Restore or discard test state. Retain the genuine application's default features; do not add arbitrary unrelated subsystems.

## Delivery gates

- [x] Pin upstream commit `6c95358d78f1eae7edb2956134b45ab43b8afd59`; Debian 12 slim, native Apache/PHP and MariaDB. Original OS/package versions differ.
- [x] Implement single-container CMS baseline, local database socket, HTTP healthcheck and loopback-only CI port.
- [ ] Validate the native CMS and the ordinary business acceptance table using a clean target.
- [ ] Define active Challenge objectives and distinct Flag locations based on the original machine, with stage prerequisites documented.
- [ ] Validate each active objective in isolated, disposable CI; exact Flag matches current release manifest and bound Challenge. Report stage-based validation separately from full-chain validation.
- [ ] Synchronize Lab README, writeup, Challenge metadata, versioned Flag manifest, catalog/web-curriculum.json, catalog/machine-research.json and applicable coverage/inventory documents using actual evidence.
- [ ] Record build size, startup time, resource measurements and CI links.
- [ ] Merge only when all active objectives and normal application checks have passed; verify main image publication separately.

No Worker changes or public exposure. Do not record unimplemented stages or tests as passed.

## CI evidence (baseline, not Flag E2E)

- [46989362422](https://github.com/10010100111000/AttackBoxModule/actions/runs/46989362422): build and startup passed; native edit persistence assertion failed. Image reported 149715598 bytes; PHP 8.2.36, MariaDB 10.11.19 in build logs.
- [46989428684](https://github.com/10010100111000/AttackBoxModule/actions/runs/46989428684): build and startup passed; anonymous search returned HTTP 403. Corrected with native CMS role permissions. Edit test now explicitly submits Save and resolves the updated article link. Both corrections require fresh CI evidence.
- No Flag E2E, release, or main merge has been completed.
