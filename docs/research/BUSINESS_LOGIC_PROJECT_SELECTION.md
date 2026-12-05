# Business Logic Arena — Open-Source Project Selection and Research Strategy

**Status:** Research shortlist; not a final source lock and not a claim that every candidate is already reproducible.  
**Date:** 2026-12-05  
**Supersedes:** ADR-001 as the overall Arena architecture.  
**Scope:** HackerOne public disclosures first; public GitHub security advisories and other source-level disclosures may supplement them when they provide better reproducible evidence.

> **Lightweight / Chinese UI update (2026-12-05):** The current priority is now smaller upstream applications with Simplified Chinese learner interfaces. See [LIGHTWEIGHT_CHINESE_BUSINESS_APPS.md](LIGHTWEIGHT_CHINESE_BUSINESS_APPS.md) for Easy!Appointments, FreeScout and Paymenter localization findings. The larger Solidus / Weblate shortlist below is retained as background research, not the immediate implementation priority.

> **University research update:** Higher-education platforms are now covered in [UNIVERSITY_SYSTEMS_PROJECT_SELECTION.md](UNIVERSITY_SYSTEMS_PROJECT_SELECTION.md). Nextcloud has been explicitly removed from the candidate list at the user's request. Use the university research document for Moodle, Open edX, OpenEduCat, Frappe Education, DSpace and Koha.

## 1. Correct project direction

The Arena is not a shopping-site collection. Start from the vulnerability's underlying business rule and state transition, then select the upstream project whose real workflow owns that rule.

A single upstream application may host many independent Challenges when its real domain supports them. Do not create a separate Web application just because the report's company belongs to a different industry. Conversely, do not force login, approvals, reservations, payments and shopping into one commerce application merely to reduce the site count.

The first project families to investigate are:

1. **Commerce, checkout and payment:** Solidus.
2. **Identity, login, account lifecycle, team membership and delegated permissions:** Weblate.
3. **University LMS / MOOC:** Moodle and Open edX.
4. **University ERP / SIS:** OpenEduCat Community Edition and Frappe Education + ERPNext.
5. **University libraries / research repositories:** Koha and DSpace.

These are separate business domains, not three differently branded storefronts. Nextcloud is not a current candidate.

## 2. Root-cause taxonomy

| Business rule / invariant | Typical failure | Appropriate project area |
|---|---|---|
| Identity proof | Registration, email change, OTP or social-login flow accepts an unverified identity | Account / authentication |
| Credential lifecycle | Password-reset token or reset session can be replayed or remains valid too long | Account recovery |
| Account binding | Social identity, email address or payment profile is linked to the wrong account | Identity / payment source |
| Permission scope | Project/team-level role grants site-wide permission, or a low-privilege action changes a protected credential | Authorization / administration |
| State machine | Client can skip checkout, approval, verification or payment states | Checkout / workflow |
| Financial invariant | Client-supplied amount or stale line price is accepted instead of the authoritative amount | Payment / order |
| Settlement authenticity | Webhook/callback is trusted without authoritative signature, amount, owner and approval checks | Payment integration |
| Idempotency / concurrency | A one-time operation or single-use entitlement can be applied repeatedly | Payment / rewards / booking |
| Reservation integrity | A valid availability window is checked but a different requested time is persisted | Booking / calendar |
| Quota / eligibility | Trial, seat, ticket, membership or usage limits are not enforced at the state-transition boundary | SaaS / subscription / ticketing |

The report title is not the root cause. Two reports with the same business impact can be separate Challenges only if their underlying invariants or vulnerable transitions differ.

## 3. Candidate A — Solidus (Commerce, checkout, payment and admin)

**Upstream:** https://github.com/solidusio/solidus  
**Project type:** Open-source Ruby on Rails e-commerce framework.  
**Why it is a strong candidate:** Several recent source-level disclosures and official security releases affect different parts of the same real application: guest carts, line-item pricing, payments, checkout state, payment-source ownership, returns and admin permissions.

### Confirmed HackerOne report candidates

| Report | Disclosed behaviour | Root cause / scenario | Evidence and status |
|---|---|---|---|
| [H1 #4179257](https://hackerone.com/reports/4179257) | Guest changes a cart line from a cheap variant to an expensive variant while the line retains the cheap price; checkout completes and inventory fulfils the expensive SKU | Existing line-item variant_id is mutable, but persisted line-item pricing is not recalculated | Report includes a local self-hosted reproduction on Solidus main commit 5ed0964851 and v4.8.1 (a15a6211db), with request specs and database read-back. **Highest-priority exact reproduction.** |
| [H1 #4180053](https://hackerone.com/reports/4180053) | A non-admin staff role with an added update_addresses permission can set an administrator's password through the address-save action | Address update accepts credential fields but does not enforce the field-level update_password permission | Report includes local reproduction on main 5ed0964851 and v4.8.1. **Important precondition:** a store must grant update_addresses to a non-admin role (or equivalent custom role). The shipped default permissions alone are not vulnerable. |

### Additional upstream security-advisory candidates

These are GitHub security advisories / maintainer disclosures, not HackerOne report IDs in the report archive. Keep their provenance distinct.

| Advisory | Disclosed behaviour | Business logic category | Version evidence |
|---|---|---|---|
| [GHSA-c2fq-w6qj-3hj4](https://github.com/solidusio/solidus/security/advisories/GHSA-c2fq-w6qj-3hj4) | Arbitrary payment amounts accepted through order/payment APIs, enabling order underpayment | Payment amount integrity | Solidus maintainers state fixes in 4.7.1 and 4.6.3 |
| [GHSA-qwqm-3jx5-rr8m](https://github.com/solidusio/solidus/security/advisories/GHSA-qwqm-3jx5-rr8m) | Checkout state can be skipped through an unvalidated state parameter | State-machine / checkout transition | Security release includes fixes in 4.7.2 and 4.6.4 |
| [GHSA-vgwx-9pm9-8qvj](https://github.com/solidusio/solidus/security/advisories/GHSA-vgwx-9pm9-8qvj) | Customer can attach another user's stored gateway payment profile to their own payment | Payment-source ownership binding | Security release includes fixes in 4.7.2 and 4.6.4 |
| [GHSA-92gv-2pxv-7gjg](https://github.com/solidusio/solidus/security/advisories/GHSA-92gv-2pxv-7gjg) | Unauthenticated tampering with / disclosure of guest-checkout credit cards through a nil-user ability | Guest identity / payment-data authorization | Security release includes fixes in 4.7.1 and 4.6.3 |

Maintainer release references:
- https://solidus.io/blog/security-releases-2026-09-09
- https://solidus.io/blog/security-releases-2026-10-07

**Assessment:** Solidus alone can support a substantial Commerce / Payment / Checkout / Admin Challenge family. Do not add a separate Restaurant application just to represent food ordering; a restaurant-like product/order workflow can be a product vertical inside a real commerce platform if a distinct report justifies it.

## 4. Candidate B — Weblate (Identity, accounts, teams and permissions)

**Upstream:** https://github.com/WeblateOrg/weblate  
**Project type:** Open-source Django translation-management and collaboration platform.  
**Why it is a strong candidate:** The community report archive lists 167 disclosed reports for Weblate, including authentication, account recovery, social identity linking, account email handling, trial quotas and role/permission boundaries.

### Strong source-level candidate

| Report | Disclosed behaviour | Root cause / scenario | Evidence and status |
|---|---|---|---|
| [H1 #4081135](https://hackerone.com/reports/4081135) | Low-privilege project creator imports a crafted project backup and obtains site-wide permissions | ProjectBackup.restore_team() restores roles without the project-team assignability filter; User.global_permissions also fails to exclude project-scoped teams | Report identifies source commit 03362ed6e6fec6c0bd9191a576e0b1173751d28f and supplies end-to-end tests showing the escalation. **High-priority exact reproduction.** |

### Account / login candidates requiring version pinning

| Report | Disclosed behaviour | Intended learning objective | Status |
|---|---|---|---|
| [H1 #1004536](https://hackerone.com/reports/1004536) | Password-reset cookie and redirect lifecycle can combine into account takeover on a shared browser | Password-reset state, cookie lifetime and token/session lifecycle | Candidate; identify exact vulnerable Weblate release and reproduce before acceptance |
| [H1 #225653](https://hackerone.com/reports/225653) | CSRF against third-party identity association leads to account takeover | Social-login account linking must prove the current user's intent and bind the provider identity to the correct account | Candidate; old OpenID provider flow and affected version need verification |
| [H1 #1087188](https://hackerone.com/reports/1087188) | Concurrent trial-start requests create multiple commercial trial entitlements and exceed plan quotas | Trial issuance must be atomic and limited per account/workspace | Candidate; inspect the original billing implementation and affected version |
| [H1 #224072](https://hackerone.com/reports/224072) | Social-auth email association flow permits two accounts to end up associated with the same email | Unique identity/email binding across local and external authentication | Low-priority candidate; report severity was None and impact needs careful reassessment |

Do not automatically turn every old Weblate report into a Challenge. Several reports have low or no severity and may describe historical behaviour that is no longer meaningful. Accept only those whose original steps, affected source and current business impact can be established.

## 5. University platforms — see dedicated research

Nextcloud was removed from the candidate list at the user's request. Do not reintroduce it as the Arena's workflow/booking platform.

The university project study is maintained separately in [UNIVERSITY_SYSTEMS_PROJECT_SELECTION.md](UNIVERSITY_SYSTEMS_PROJECT_SELECTION.md). Current shortlist:
- Moodle — strongest first university Lab, with Chinese university usage evidence and many official business-workflow disclosures.
- Open edX — account activation, staff-role and grade-passback workflows; more complex deployment.
- OpenEduCat Community Edition — dedicated higher-education ERP candidate; adoption figures are vendor-reported and vulnerability research remains to be done.
- Frappe Education + ERPNext — secondary education ERP candidate; public issue #406 remains unverified.
- DSpace and Koha — institutional repository and library workflows.

## 6. Optional candidate — AVideo (Media monetization and payment callbacks)

**Upstream:** https://github.com/WWBN/AVideo  
**Relevant advisory:** [GHSA-95jh-7r58-xmxw](https://github.com/WWBN/AVideo/security/advisories/GHSA-95jh-7r58-xmxw)

The disclosed Authorize.Net webhook flaw can credit arbitrary wallet amounts and activate subscriptions using attacker-controlled payload fields when an invalid signature is accepted because a transaction lookup succeeds. The fix is in commit 033e83ae904cacb99495dbea7cbcfb3738cf42e4; its parent 36dfae22059fbd66fd34bbc5568a838fc0efd66c contains the vulnerable flow.

AVideo is relevant because it combines video access, wallet credits, subscriptions and pay-per-view, rather than being another storefront. **However, its repository LICENSE uses the JSON license with a “Good, not Evil” restriction.** Do not adopt it as a training source until the licence compatibility has been reviewed. It is a research lead, not an approved source.

## 7. Source acceptance standard

A report becomes an implementation task only after the following evidence is recorded:

1. Original HackerOne report or official advisory, not only a third-party summary.
2. Exact upstream repository and licence.
3. Exact vulnerable tag or commit, plus the fixed tag/commit when available.
4. The relevant controller, service, model, state machine or event handler identified in source.
5. A normal user workflow that reaches the affected operation.
6. A local reproduction against the pinned upstream source, with a negative control.
7. A minimal patch or test-only variant showing that the reproduction fails when the missing invariant is enforced.
8. A persistent business-state change proving impact (order, payment, wallet ledger, account, role, approval or booking).
9. A Flag reached through the natural application workflow, never through a special flag endpoint.
10. An independent player-side HTTP/browser test and restart/persistence test.

Classify each implementation honestly:
- **Exact upstream reproduction:** the vulnerable upstream code/version is used.
- **Upstream extension reproduction:** the real upstream app is used with a real open-source extension/plugin and its affected version.
- **Report-guided adaptation:** the original target is proprietary or its source is unavailable; the disclosed business rule is reconstructed in an upstream project. Never claim this is the original vendor implementation.
- **Original scenario:** explicitly labelled as original, not attributed to a HackerOne report.

## 8. Architecture and implementation rules

- The overall Arena is a collection of business-domain Labs, not one giant shopping application.
- Each upstream project may host multiple Challenges if they exercise distinct business invariants.
- One project may cover several domains; do not split it by industry label alone.
- Keep normal product workflows intact. Learners should use the real UI and ordinary user journeys. Do not create exploit buttons, obvious challenge-only pages or hard-coded success APIs.
- Use APIs when the original application actually exposes them, but do not make undocumented API enumeration the default discovery route if a normal browser workflow exists.
- Do not use Docker Compose. Decide packaging after source selection. Keep each Lab target self-contained; do not force unrelated runtimes into one container if doing so requires replacing upstream internals or makes the image unreasonably large.
- One Lab can have one Docker image and multiple Challenge records. The overall Arena can have multiple such Labs.
- CI should verify the application starts, the normal workflow works, the specific business invariant is violated in the intended way, the negative control behaves as expected, Flags match the immutable manifest, and business state persists after restart. CI should not be treated as a substitute for manual browser exploration.

## 9. Existing MarketHub / Restaurant prototype status

The current Flask MarketHub and Market Street Kitchen code was written as a custom reconstruction. It is useful as a temporary behaviour sketch, but it is **not** a reproduction of the upstream source used by Semrush, Stripe, Reverb, Zomato or Upserve.

Do not continue expanding those two custom Flask applications as if they were the final Arena. Their scenarios should be re-evaluated against the upstream project shortlist above:
- Commerce scenarios should move to the real Solidus source where the report and business workflow fit.
- Restaurant-specific order cases should be considered as a vertical inside a commerce project only when a real source-backed workflow justifies them; a separate Restaurant app is not a goal.
- Account, password, social-login and role scenarios belong in an identity-capable upstream project such as Weblate.
- Approval and booking scenarios belong in a workflow platform such as Nextcloud.

No PR, production image or final Lab release is implied by this research document.
