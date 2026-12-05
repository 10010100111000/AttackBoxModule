# HackerOne Business Logic Arena — Research & Scope

**Status:** Research plan; no runtime Lab, Challenge, Flag, Docker image or Worker change is claimed by this document.  
**Research snapshot:** 2026-12-05.  
**Proposed Lab slug:** \`business-logic-arena\`.

## Product direction

Build a large, browser-first collection of realistic business-logic training sites, not a single three-vulnerability storefront.

The target product is one Web-only Lab / one Linux Docker image containing multiple independent-looking Web applications, each with its own business identity, navigation, normal workflows, roles and persistent business records. **MarketHub is retained as the first planned application, not discarded or replaced by the larger collection.** Its original three HackerOne-derived scenarios remain in scope and can be expanded with additional evidence-backed business workflows. Learners enter through several hostnames that resolve to the same target IP. There is no SSH foothold, Linux privilege escalation or Root objective in this Lab.

Initial planning target: **6–8 Web applications and approximately 20–30 independently assessed business-logic scenarios**, subject to source verification and implementation feasibility. This is a planning target, not a promise that all candidates below will be implemented.

### Proposed Web applications

| Site | Business scope | Candidate scenario families |
|---|---|---|
| Store & Restaurant | Catalogue, cart, variants, checkout, shipping, orders | Negative/fractional quantities, modifier limits, order totals, coupon usage, free-ticket quantities |
| Payments & Wallet | Payment intents, settlement, wallet top-up, linked payment sources | Amount mismatch, untrusted payment callback, payment-order reuse, wallet ownership, duplicate payout |
| SaaS & Subscription | Plans, trials, renewals, seats, premium features | Trial reuse, plan/entitlement validation, failed-payment state, plan eligibility |
| Rewards & Gift Cards | Loyalty points, gift cards, reward claims, credits | Rewards before settlement, duplicate redemption, daily-use limits, concurrent credit transfer |
| Booking & Mobility | Reservations, ticketing, trips, cancellations, ratings | Quantity/price mismatch, invalid payment type, cancellation/state consistency, trip ownership |
| Team & Approval | Invitations, memberships, review and approval workflows | Duplicate invitations, invitation acceptance, approval-state tampering, stale-file approval |
| MarketHub — Creator Marketplace | Article catalogue, buyer cart, wallet checkout, merchant billing, fee offers, gift cards and premium publications | Semrush-style negative-quantity pricing, Stripe-style one-time fee-offer replay, Reverb-style gift-card redemption race; later add coupon reuse, refund/cancellation consistency, seller settlement and membership entitlements where supported by real disclosures |
| Account Lifecycle | Signup, verification, contact changes, password recovery | Missing OTP step, verification state mismatch, one-time token reuse |

The exact hostnames and routing contract will be fixed after the site inventory is approved. A likely pattern is one hostname per application (for example, \`shop.ttp.test\`, \`wallet.ttp.test\`, \`booking.ttp.test\`), all pointing to the same Lab IP and HTTP listener.

## Evidence-first report selection

The public disclosure index used for discovery currently lists **358 reports** under Business Logic Errors. It is a community-maintained archive and must not be treated as an official HackerOne export or as proof that every indexed report is suitable.

- Index: https://github.com/ajaysenr/HackerOne-Disclosed-Reports/blob/main/by-weakness/business-logic-errors.md
- Archive README and data description: https://github.com/ajaysenr/HackerOne-Disclosed-Reports
- HackerOne's explanation of business-logic weaknesses: https://www.hackerone.com/blog/how-business-logic-vulnerability-led-unlimited-discount-redemption

A report only becomes a Lab candidate after reviewing the original HackerOne disclosure, confirming the expected business rule and actual result, identifying the root cause, checking whether a useful PoC or sufficiently detailed official summary exists, and deciding whether it can be reproduced safely in a self-contained local application.

### MarketHub — retained first application and initial scenarios

MarketHub remains a planned first Web application within the Arena. It is not the whole Arena, but neither is it cancelled. Keep its existing business identity and the following three initial scenarios as a coherent starting set:

| MarketHub Challenge | Public report | Root cause / learning objective | Planned business outcome |
|---|---|---|---|
| Article Pricing | [#771694 Semrush](https://hackerone.com/reports/771694) | Negative quantities accepted in server-side order arithmetic | A real article order is underpaid and the purchased article entitlement exposes its content |
| Fee Offer | [#1849626 Stripe](https://hackerone.com/reports/1849626) | A one-time offer can be replayed; idempotency is missing, and concurrency is not required | Replayed acceptances create duplicate fee-credit ledger entries and expose an ordinary reconciliation record |
| Gift Card Redemption | [#759247 Reverb](https://hackerone.com/reports/759247) | Check/use race in single-use gift-card redemption | Concurrent requests create multiple wallet-credit ledger entries which can be spent through normal checkout |

These three are a first implementation slice, not a limit on MarketHub's eventual size. Candidate additions such as coupon redemption, refund/cancellation state consistency, seller commissions/settlements, purchase entitlements and account-level rewards must each be backed by a distinct report or a clearly labelled original scenario. Do not add variants that merely repeat the same root cause under different names.

### Initial high-value candidates

| Report | Business | Disclosed mechanism | Evidence / fit |
|---|---|---|---|
| [#771694 Semrush](https://hackerone.com/reports/771694) | Article marketplace | Negative item quantities reduce the server-calculated order total | Detailed public PoC; strong Store candidate |
| [#403783 Zomato](https://hackerone.com/reports/403783) | Restaurant ordering | Fractional item quantity changes the order amount | Detailed web workflow; strong Store candidate, distinct from negative quantities |
| [#364843 Upserve](https://hackerone.com/reports/364843) | Restaurant ordering | A negative-quantity line changes the total price | Detailed report; compare with #771694 and avoid redundant implementation unless the accounting path differs |
| [#361960 Upserve](https://hackerone.com/reports/361960) | Restaurant ordering | Client-side modifier limits are not enforced by the server | Detailed public PoC; strong product-configuration candidate |
| [#357929 Reverb](https://hackerone.com/reports/357929) | Product marketplace | Zero/invalid quantity handling permits a free purchase | Public PoC; verify exact quantity semantics before implementation |
| [#422331 AAF](https://hackerone.com/reports/422331) | Ticketing | Ticket add-on quantity can be altered to create a zero-price order | Public steps; strong ticketing candidate |
| [#3426839 AWS VDP](https://hackerone.com/reports/3426839) | Merchandise store | A free-shipping coupon is reusable across orders without redemption accounting | Detailed public disclosure; strong coupon candidate |
| [#1408782 Zomato](https://hackerone.com/reports/1408782) | Wallet top-up | The requested wallet amount and amount actually paid are not cross-checked | Detailed two-step disclosure; origin is mobile/payment API, assess a browser workflow reconstruction separately |
| [#682617 Starbucks](https://hackerone.com/reports/682617) | Stored-value card | Forged payment-success callback credits a card without a completed payment | Official summary is useful, but full public PoC is unavailable; research before acceptance |
| [#1213765 Reddit](https://hackerone.com/reports/1213765) | Digital coin purchase | A lower-priced payment order is associated with a higher-value coin purchase | Detailed public PoC; strong payment-order binding candidate |
| [#938021 Zomato](https://hackerone.com/reports/938021) | Membership payment | A third-party wallet identifier is not bound to the authenticated user's identity | Detailed root-cause explanation; good cross-account payment candidate |
| [#1420697 lemlist](https://hackerone.com/reports/1420697) | SaaS subscription | Paid features remain usable after failed payment and subscription cancellation | Detailed browser workflow; strong subscription state-machine candidate |
| [#1087188 Weblate](https://hackerone.com/reports/1087188) | SaaS trial | Concurrent trial claims create multiple trial entitlements | Detailed public PoC; strong trial/race candidate |
| [#3183520 pixiv](https://hackerone.com/reports/3183520) | Membership entitlement | Non-premium account changes a premium-only advertising preference | Detailed public PoC; strong entitlement enforcement candidate |
| [#882848 GitLab](https://hackerone.com/reports/882848) | SaaS plan eligibility | User purchases an EDU/OSS-only plan without satisfying the eligibility rule | Public steps; assess impact and exact plan semantics before implementation |
| [#592803 WooCommerce](https://hackerone.com/reports/592803) | Loyalty points | Cash-on-delivery orders trigger reward points before payment settlement | Detailed root cause and remediation; strong rewards candidate |
| [#759247 Reverb](https://hackerone.com/reports/759247) | Gift card | Concurrent redemption of one gift card creates multiple wallet credits | Detailed public report; strong race-condition candidate |
| [#486629 Zomato](https://hackerone.com/reports/486629) | Membership benefit | Same daily restaurant benefit can be claimed repeatedly | Original asset is Android; only adapt if a Web workflow can preserve the underlying rule without falsely claiming exact app reproduction |
| [#974892 Helium](https://hackerone.com/reports/974892) | Organization credits | Concurrent credit transfers create extra free data credits | Detailed public PoC; assess whether the domain is suitable for this Web-only Lab |
| [#1543159 Reddit](https://hackerone.com/reports/1543159) | Advertising workflow | Campaign approval/effective state can be changed without payment or review | Detailed public disclosure; strong approval state-machine candidate |
| [#3610332 Nextcloud Approval](https://hackerone.com/reports/3610332) | File approval | Omitting the file ETag bypasses the freshness check and approves changed content | Detailed disclosure and CVE-2026-82982; strong real open-source application candidate |
| [#1285538 Omise](https://hackerone.com/reports/1285538) | Team membership | Concurrent invitation requests create duplicate team invitations | Detailed public PoC; strong team workflow candidate |
| [#1663361 Slack](https://hackerone.com/reports/1663361) | Workspace membership | Workspace admin can add a user without that user's invitation acceptance | Official summary; verify full reproduction details before acceptance |
| [#3255473 Hover](https://hackerone.com/reports/3255473) | Account registration | Omitting the OTP field bypasses email verification | Detailed public PoC, but report severity is None; assess practical security impact and don't treat report classification alone as validation |
| [#2588329 inDrive](https://hackerone.com/reports/2588329) | Account lifecycle | Phone-number change accepts an invalid OTP | Detailed disclosure; original is mobile-focused, adaptation needs separate evidence |
| [#162199 Uber](https://hackerone.com/reports/162199) | Ride payment | Invalid payment type is accepted, producing a free ride | Official summary; detailed PoC unavailable in this archive |
| [#724522 Uber](https://hackerone.com/reports/724522) | Trip feedback | Trip rating operation does not verify that the trip belongs to the current user | Official summary; useful cross-object workflow candidate |

### Candidates not accepted yet

The following are discovery leads only because the public record currently lacks enough technical detail, has uncertain impact, is mobile-only, or may overlap an already selected root cause:

- [#2131224 LinkedIn](https://hackerone.com/reports/2131224) — free Sales Navigator trial pricing; report summary only.
- [#1009046 Stripo](https://hackerone.com/reports/1009046) and [#1166993 Stripo](https://hackerone.com/reports/1166993) — premium templates on a free plan; no useful public PoC in the archive.
- [#307239 Coinbase](https://hackerone.com/reports/307239) — double payout via PayPal; summary only.
- [#512968 Zomato](https://hackerone.com/reports/512968) — order amount manipulation; no useful public PoC in the archive.
- [#511044 Zomato](https://hackerone.com/reports/511044) — free Gold membership through plan ID tampering; mobile-origin report.
- [#486629 Zomato](https://hackerone.com/reports/486629) — Android-origin membership benefit reuse.
- [#1070510 Streamlabs](https://hackerone.com/reports/1070510) — relies on manipulating a response in the local client; not a preferred server-side business-logic scenario.
- [#724522 Uber](https://hackerone.com/reports/724522) — authorization issue over trip ratings; keep separate from pure price/payment scenarios.

## Authenticity policy

1. Prefer a real upstream application and the actual affected version when source code, license and dependency compatibility allow it.
2. For proprietary applications whose source is not public, reconstruct the observed business workflow from the disclosure. Do not claim to have the original product source or reproduce its private implementation.
3. Every reconstruction must identify which parts are original upstream, which parts are reconstructed from public observations, and which training modifications were added.
4. Use real database records, state transitions, permissions, ledgers, checkout and settlement logic. No fake API, hard-coded success response, mock payment gateway response, test-only bypass or Flag-specific route.
5. Keep the learner's discovery browser-first: normal pages, navigation, forms, carts, billing, account settings and approval screens. HTTP requests may be inspected as part of the normal browser workflow, but don't make undocumented API enumeration the default entry point.
6. Keep external money movement disabled. Payment and wallet flows must use a local ledger and deterministic local settlement simulator; never contact real payment providers.
7. Separate root causes even when the business impact looks similar. Negative quantities, fractional quantities, replayable coupons, unbound payment orders and non-atomic redemption are not one generic “price manipulation” challenge.
8. A report with only a title or a vague summary is not accepted until the original report and reproduction evidence have been reviewed.

## Runtime and platform proposal

- One Lab: \`business-logic-arena\`.
- One Linux Docker image, with a reverse proxy and multiple host-routed Web applications.
- One target IP and one HTTP entry point; several hostnames resolve to that same target.
- Independent application modules, database records and user roles; no SSH, foothold, local privilege escalation or Root stage.
- The Lab is reusable by many independent Challenge records. Each Challenge assesses one coherent business rule or a short, causally related workflow.
- Each Flag belongs to a natural business record or resource made accessible by the demonstrated business action (for example an order receipt, paid publication, wallet ledger, premium entitlement or approval record). Do not add a fake “get flag” route.
- Keep all apps discoverable and normally usable. A page visible to the learner must work or be intentionally non-interactive; don't leave broken 404/503 navigation or a collection of exploit-only pages.
- Use a common runtime only where it doesn't undermine authenticity. If a scenario needs an actual upstream app or affected dependency, prefer that component over forcing every app into the same framework.

## Verification gates

For every accepted scenario:

1. Record the intended business rule and normal user workflow.
2. Record the original disclosure's expected vs actual behaviour, roles, prerequisites and impact.
3. Identify the root cause and affected server-side operation.
4. Build a real browser workflow and persistent business data.
5. Prove the normal case succeeds and the exploit case changes a real business state.
6. Prove a negative case is rejected (for example wrong owner, invalid amount, duplicate redemption after a successful atomic claim, unpaid subscription).
7. For race conditions, prove sequential control behaviour and repeated concurrent outcomes; measure stability rather than relying on one successful run.
8. Verify every Flag from an independent player-side HTTP/browser client through the intended business workflow.
9. Verify immutable Flag Manifest, seed data and Challenge answers; restart persistence; build/startup/health/port and resource limits.
10. Write the Lab README and one root-cause-driven Lab writeup, then generate the per-Challenge writeups from the shared source as required by repository standards.

## Initial implementation order

1. Complete source verification and deduplication for the candidate list.
2. Freeze the first application inventory and hostname map.
3. Build the common Lab shell and the first two complete Web applications.
4. Implement and independently validate their business scenarios before adding more sites.
5. Expand application-by-application until the first release target is met; do not turn the first release into a collection of unfinished pages.

No runtime implementation or Challenge files are changed by this research plan.
