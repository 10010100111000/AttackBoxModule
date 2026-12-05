# Lightweight Business-Logic Projects with Simplified Chinese UI

**Research date:** 2026-12-05  
**Status:** Candidate shortlist; no project is accepted as a final Lab until its vulnerable version and normal business workflows are reproduced.  
**User-facing language requirement:** Simplified Chinese (zh-CN). Do not make the learner operate an English UI.

## 1. Selection rule

The previous shortlist over-weighted the number of features and the size of the ecosystem. The current direction prioritises:

1. Small, self-hostable upstream applications.
2. A built-in Simplified Chinese UI, or a realistically completable Chinese locale.
3. Several distinct business invariants in the same real application.
4. Public HackerOne reports or official GitHub security advisories with source/version evidence.
5. One pinned upstream version that can reproduce multiple useful cases.
6. Natural browser workflows and persistent business-state changes.

The learner-facing UI, Challenge briefs, hints and writeups must be Simplified Chinese. Upstream source identifiers and developer-facing source code can remain English; the learner should not need to read English to complete the Lab.

## 2. Candidate comparison

Repository sizes below are GitHub repository metadata snapshots, not built image sizes.

| Project | GitHub repo size | Stars snapshot | License | Simplified Chinese status | Business domain |
|---|---:|---:|---|---|---|
| Easy!Appointments | ~51 MB | ~4.5k | GPL-3.0 | Built-in Chinese locale; separate Traditional Chinese locale | Appointment / provider / customer / calendar |
| FreeScout | ~29 MB | ~4.7k | AGPL-3.0 | Built-in zh-CN locale | Helpdesk / customer / staff / mailbox / invitation |
| Paymenter | ~16 MB | ~2.9k | MIT | Upstream has zh, but it is Traditional Chinese and contains untranslated English strings | Billing / subscription / payment / credits / services |

## 3. Candidate A — Easy!Appointments

**Upstream:** https://github.com/alextselegidis/easyappointments  
**License:** GPL-3.0  
**GitHub repo size snapshot:** ~51 MB  
**Languages:** PHP / CodeIgniter, MySQL.

### Chinese UI

The upstream repository includes:
- application/language/chinese/
- application/language/traditional-chinese/

The Simplified Chinese translations_lang.php contains 595 lines, matching the English translation file's 595 lines. The current translation is usable but has some awkward punctuation and terminology that should be polished before release. It is a real upstream locale, not an external browser translation.

### Public business-logic / authorization disclosures

| Advisory | Business rule failure | Version evidence |
|---|---|---|
| [GHSA-w8xc-8g92-v77h / CVE-2026-52839](https://github.com/alextselegidis/easyappointments/security/advisories/GHSA-w8xc-8g92-v77h) | Provider isolation is enforced in appointment search but not in appointments/store and appointments/update; a provider can create or reassign appointments in another provider's calendar. The store path also commits the row before a later type error. | Affected <= 1.5.2; no patched version is listed in the advisory. |
| [GHSA-xgr6-pqjv-3pf8 / CVE-2026-52837](https://github.com/alextselegidis/easyappointments/security/advisories/GHSA-xgr6-pqjv-3pf8) | Public appointment-reschedule view embeds the full customer record in HTML/JavaScript although the UI only needs first and last name. | Affected <= 1.5.2; no patched version is listed in the advisory. |
| [GHSA-8hm4-r66f-29wr / CVE-2026-52841](https://github.com/alextselegidis/easyappointments/security/advisories/GHSA-8hm4-r66f-29wr) | Google OAuth provider binding accepts a caller-supplied provider ID and saves the attacker's Google token against another provider's settings. | Affected <= 1.5.2; no patched version is listed in the advisory. |
| [GHSA-4vmm-5qvc-w5p7 / CVE-2026-55651](https://github.com/alextselegidis/easyappointments/security/advisories/GHSA-4vmm-5qvc-w5p7) | Customer search exposes appointment hashes belonging to other users; reusing a hash permits another provider's appointment to be modified or deleted. | Affected >= 1.5.2; fixed in 1.6.0. |

**Version intersection:** 1.5.2 is a common vulnerable-version candidate for all four advisories. This is a promising single-release target, but it still requires a local build and independent reproduction. The advisories are maintainer-published GitHub security advisories, not HackerOne reports. Their severities differ; do not count them as four equivalent or already-verified Challenges.

### Natural workflow coverage

- Public customer booking and rescheduling.
- Provider calendars and availability.
- Staff / provider / secretary accounts.
- Customer profiles and appointment ownership.
- Google Calendar OAuth binding and synchronisation.

**Assessment:** Best current Simplified-Chinese-ready candidate for a compact, coherent business-logic Lab. It naturally covers appointment ownership, customer identity, data minimisation, OAuth account binding and lifecycle integrity.

**Deployment caveat:** The upstream development compose file includes optional services such as mail testing, LDAP, CalDAV and phpMyAdmin. The minimum runtime and a one-app-container packaging approach must be established separately; do not copy the full development stack into the target by default.

## 4. Candidate B — FreeScout

**Upstream:** https://github.com/freescout-help-desk/freescout  
**License:** AGPL-3.0  
**GitHub repo size snapshot:** ~29 MB  
**Languages:** PHP / Laravel, MySQL or MariaDB.

### Chinese UI

The upstream application explicitly lists zh-CN as 简体中文 in its locale registry:
- app/Misc/Helper.php
- resources/lang/zh-CN.json
- resources/lang/zh-CN/

The main Simplified Chinese translation file is approximately 37 KB / 797 lines. Some labels and fragments remain in English or have rough phrasing, so the locale should receive a focused terminology and completeness pass. The UI is nevertheless already substantially localised.

### Public business-logic disclosures

| Advisory | Business rule failure | Version evidence |
|---|---|---|
| [GHSA-7h5m-q39p-h849 / CVE-2025-48476](https://github.com/freescout-help-desk/freescout/security/advisories/GHSA-7h5m-q39p-h849) | User-profile workflow allows a user with user-edit/mailbox-edit rights to change a protected user's password without following the intended field-level permission flow. | Affected < 1.8.180; fixed 1.8.180. |
| [GHSA-2c82-qx7x-35h8 / CVE-2025-48477](https://github.com/freescout-help-desk/freescout/security/advisories/GHSA-2c82-qx7x-35h8) | Mailbox settings mass assignment: permission to edit auto-reply text or basic mailbox fields permits changes to unrelated mail configuration fields. | Affected < 1.8.180; fixed 1.8.180. |
| [GHSA-fqjj-79j2-8qx6 / CVE-2025-48478](https://github.com/freescout-help-desk/freescout/security/advisories/GHSA-fqjj-79j2-8qx6) | User creation workflow accepts additional fillable fields that should not be controlled by the caller. | Affected < 1.8.180; fixed 1.8.180. |
| [GHSA-7fjp-538q-9vrf / CVE-2025-48482](https://github.com/freescout-help-desk/freescout/security/advisories/GHSA-7fjp-538q-9vrf) | Customer edit workflow accepts changes to channel/channel_id outside the intended flow. | Affected < 1.8.180; fixed 1.8.180. |
| [GHSA-627h-pc3c-w68h / CVE-2025-48481](https://github.com/freescout-help-desk/freescout/security/advisories/GHSA-627h-pc3c-w68h) | Locale removal workflow fails to enforce the intended sequence / restrictions. | Affected < 1.8.180; fixed 1.8.180. |
| [GHSA-c8rg-2r2h-5vgc](https://github.com/freescout-help-desk/freescout/security/advisories/GHSA-c8rg-2r2h-5vgc) | Concurrent redemption of one invitation creates multiple authenticated sessions for the same invited account. | Tested on 1.8.247; affected < 1.8.248; fixed 1.8.248. |

**Important deduplication:** Several May 2025 FreeScout reports are a related mass-assignment / workflow-enforcement family (CWE-841). They must not automatically become five separate Challenges. The invitation concurrency disclosure is a different root cause and has an explicit concurrent reproduction. Keep only cases with meaningfully different business outcomes.

### Natural workflow coverage

- Staff invitation and account activation.
- User creation and password lifecycle.
- Mailbox roles and configuration.
- Customer records and channel assignment.
- Conversations, drafts, replies, assignment, merge, archive and delete.
- Shared mailbox access and team collaboration.

**Assessment:** Best small Chinese-ready candidate for account, invitation, team permissions and customer-support workflow scenarios. It complements Easy!Appointments rather than duplicating its scheduling domain.

## 5. Candidate C — Paymenter

**Upstream:** https://github.com/Paymenter/Paymenter  
**License:** MIT  
**GitHub repo size snapshot:** ~16 MB  
**Languages:** PHP / Laravel.

### Chinese UI status

The upstream has lang/zh/, but the strings are Traditional Chinese (for example 帳戶, 服務, 檢視, 變更) rather than Simplified Chinese. Sampled auth.php, account.php, services.php, invoices.php, product.php and general.php also contain untranslated English strings.

**Decision:** Paymenter does not pass the Simplified Chinese requirement out of the box. Keep it as a high-value business-logic candidate only if a complete zh-CN locale is added and checked for missing keys. Do not ask the learner to use the existing mixed Traditional Chinese / English locale.

### Business domain

- Customer accounts and email verification.
- Product plans and configuration options.
- Checkout, invoices and payment gateways.
- Credits / account balance.
- Subscription renewals, upgrades, downgrades and cancellations.
- Service provisioning and suspension.
- Coupons and support tickets.
- Staff roles and admin workflows.

The upstream source is compact and contains many business invariants, making it attractive once localisation is complete.

## 6. Other Chinese-first leads not promoted

### Xboard

**Upstream:** https://github.com/cedar2025/Xboard  
**License:** MIT  
**GitHub repo size snapshot:** ~74 MB.

Xboard is a Chinese-origin subscription/panel system with account, plan, payment and quota concepts. The current README and deployment documentation are primarily English, the repository is under light maintenance, and this pass did not find a sufficiently strong set of distinct, maintainer-confirmed business-logic disclosures. Keep as a future audit lead, not a current selection.

### Dujiaoka

**Upstream:** https://github.com/assimon/dujiaoka

The repository README announces that the project stopped updates and maintenance on 2026-02-12 and directs users to Dujiao-Next. The repository is small and Chinese, but the original project is archived and the root LICENSE file is absent despite a README MIT badge. Do not use it as a final source until licensing and maintenance provenance are resolved.

## 7. Recommended order

| Priority | Project | Why |
|---|---|---|
| 1 | Easy!Appointments | Built-in Simplified Chinese; four useful public advisories have a promising common 1.5.2 version; compact single business domain. |
| 2 | FreeScout | Built-in Simplified Chinese; smaller repository; real account, invitation, mailbox, customer and conversation workflows; one well-documented invitation race. |
| 3 | Paymenter | Smallest and richest billing candidate, but requires a complete Simplified Chinese locale before learner use. |
| Watch | Xboard | Chinese-origin subscription system, but no sufficiently strong disclosure set confirmed in this pass. |
| Exclude for now | Dujiaoka | Archived and license provenance needs resolution. |

## 8. Chinese-language acceptance gate

Before any project is presented as learner-ready:
1. The default learner locale is Simplified Chinese (zh-CN / zh-Hans).
2. Navigation, account flows, error messages, business pages, emails and challenge-visible status messages are translated.
3. No unexplained English strings remain in the primary learner workflow.
4. Challenge titles, descriptions, hints, learning objectives and writeups are authored in Simplified Chinese.
5. English upstream documentation is converted into a Chinese deployment and troubleshooting guide.
6. Technical identifiers that learners must recognise (HTTP methods, parameter names, API fields, protocol names) remain literal where needed, with a short Chinese explanation.
7. Missing locale keys are checked automatically in CI.

## 9. Research acceptance gate

A public advisory is a research lead, not automatically a Challenge. Before accepting it:
- Pin the exact vulnerable upstream tag/commit.
- Verify the affected version and any fix version.
- Read the actual source path and identify the business invariant.
- Reproduce through the normal user-facing workflow.
- Record the persistent business-state change.
- Add a negative control and an independent player-side HTTP/browser test.
- Deduplicate advisories that share the same root cause.
- Keep official GitHub advisories, HackerOne disclosures, external reports and original scenarios clearly distinguished.

No production image, PR or final Lab release is implied by this shortlist.
