> **Superseded by the multi-project research decision (2026-12-05).** The decision below was based on treating MarketHub and Restaurant as one Commerce application. The user clarified that the overall Business Logic Arena must cover multiple business domains and use different upstream open-source projects where necessary. Do not use this ADR as the overall Arena architecture. Its narrower observation remains valid: restaurant-ordering vulnerabilities can be hosted inside a Commerce application rather than creating a second restaurant storefront.

# ADR-001: Commerce application boundary

**Status:** Accepted for the Business Logic Arena design  
**Date:** 2026-12-05

## Decision

Restaurant ordering is not a separate Web application in the Arena. It is a business vertical inside the single Commerce / Marketplace application.

The same Commerce application must cover digital publications, physical goods, restaurant dishes, bundles and other purchasable items. The learner should encounter one coherent marketplace/storefront, one account system and one set of commerce workflows, not separate Marketplace and Restaurant sites that duplicate the same shopping logic.

## Shared commerce capabilities

The Commerce application owns the common workflows:

- Customer and merchant accounts, roles and ownership.
- Product catalogue, categories, variants and product detail pages.
- Cart and server-side quantity / price calculation.
- Checkout, payment state, order history and receipts.
- Coupons, discounts, gift cards, wallet credits and refunds.
- Loyalty / rewards ledger and entitlement delivery.
- Merchant billing, commissions and settlement records.

## Domain-specific extensions inside Commerce

A product or merchant can carry vertical-specific attributes without creating another Web application:

- Restaurant products: menu sections, sides/modifiers, preparation notes, pickup/delivery and cash-on-delivery rules.
- Digital products: download/content entitlement and post-purchase delivery.
- Physical products: stock, shipping, fulfilment and returns.
- Bundles/services: component eligibility, booking or fulfilment constraints where they remain part of the purchase lifecycle.

Restaurant scenarios #403783, #361960 and #592803 remain in scope, but must be implemented as restaurant product/order/rewards cases within the Commerce application. They must not be hosted by a second Restaurant Flask app or separate hostname.

## Application boundary for other business domains

A separate Web application is justified only when the business domain has a genuinely different primary lifecycle and data model, for example:

- SaaS subscription lifecycle and plan entitlement management.
- Enterprise approvals, procurement and review workflows.
- Identity verification and account recovery.
- Booking / ticketing when reservation inventory and lifecycle are the primary domain.

A domain may instead be implemented as a module inside Commerce when its state and actions are naturally part of a purchase, payment, order, refund, fulfilment or rewards lifecycle. Do not create a separate site merely to represent another industry or report.

## Upstream source and reproduction standard

The current MarketHub and Market Street Kitchen Flask applications are prototypes written for the initial exploration. They are not reproductions from upstream open-source source code and are not the final source strategy.

Before finalising the Commerce implementation:

1. Evaluate an actual upstream open-source commerce platform and pin a specific version / commit.
2. Inspect its real cart, product, quantity, modifier, payment, order-state, refund and rewards code paths.
3. Map each HackerOne report to the relevant upstream component and establish whether the disclosed root cause can be reproduced in that version.
4. Prefer the real affected open-source component or extension when source and version are available.
5. Where the original target is proprietary (for example, Zomato or Upserve), describe the work as a report-driven reconstruction implemented within the upstream Commerce application. Do not claim it is the original vendor implementation.
6. Record source repository, commit/tag, licence, affected component, patch/diff and independent player-side evidence for every reproduced scenario.

WooCommerce is an initial candidate for investigation, not yet a final platform selection. Its public repository contains the WooCommerce core source, and its official developer documentation describes support for physical and digital goods, subscriptions, content and appointments. The Points and Rewards behaviour described in WooCommerce documentation is also relevant to the COD / Processing rewards disclosure, but extension source availability and the exact affected version still require verification.

## Current branch status

The existing two-Flask-app implementation is retained only as a prototype/evidence harness. It must not be presented as the final architecture. The Restaurant app, duplicate accounts, cart and order models, host route and database are to be merged/replaced by the single Commerce implementation after upstream evaluation. No PR or production image is implied by this ADR.
