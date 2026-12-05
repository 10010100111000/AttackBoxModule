# Business Logic Arena

**Overall Lab status: in progress.** This is one Web-only Linux Docker target designed to host multiple independent business applications. MarketHub is the first implemented application. The Arena is intentionally larger than MarketHub and will gain additional sites as their normal business workflows and report-backed scenarios are completed.

## Application inventory

| Hostname | Application | Current scope | Status |
|---|---|---|---|
| arena.ttp.test | Arena landing page | Collection entry point and navigation | Implemented |
| market.ttp.test | MarketHub | Creator articles, accounts, cart, wallet checkout, orders, merchant billing, fee credits and gift cards | First application implemented; three player paths verified in CI |

Planned next sites include restaurant ordering, payment and wallet workflows, SaaS subscriptions, booking/mobility, team/approval and digital marketplace services. They are not shown as available until their ordinary workflows are implemented and tested.

All hostnames resolve to the same target IP. Add arena.ttp.test and market.ttp.test to the learner's hosts file. The public service listens on TCP/8000:
- http://arena.ttp.test:8000/
- http://market.ttp.test:8000/

## MarketHub source and fidelity

MarketHub is an original Flask/SQLite training application reconstructed from disclosed HackerOne business outcomes. It does not copy proprietary Stripe, Semrush or Reverb source code, contact those services, or claim to reproduce their private implementation.

- [Semrush HackerOne #771694](https://hackerone.com/reports/771694): negative article quantities affect server-side order arithmetic.
- [Stripe HackerOne #1849626](https://hackerone.com/reports/1849626): repeated acceptance of a one-time fee offer creates repeated fee credits; concurrency is not required.
- [Reverb HackerOne #759247](https://hackerone.com/reports/759247): concurrent redemption of one gift card credits the wallet more than once.
- [HackerOne's Stripe analysis](https://www.hackerone.com/blog/how-business-logic-vulnerability-led-unlimited-discount-redemption).

The application uses real SQLAlchemy records and normal HTML forms. The public catalogue, registration/login/logout, shopping cart, quantity editing/removal, wallet-funded checkout, order history/receipts, merchant billing, fee-credit ledger and gift-card redemption are database-backed. Full article content is available only after an entitlement exists or the article is free.

## Demo accounts and initial state

- Merchant/buyer: mira@markethub.test / market2026.
- Secondary buyer for negative authorization checks: noah@market.test / noah-market-2026.
- Mira's wallet begins with $20.00.
- One $25.00 gift card is shown on the Wallet page.
- One $20,000 fee offer is shown on the Billing page.
- Runtime database: /var/lib/business-logic-arena/markethub.sqlite3.

## MarketHub Challenge plan

| Challenge | Report | Root cause | Business consequence |
|---|---|---|---|
| Article Pricing | Semrush #771694 | Negative line-item quantity is accepted in server-side order arithmetic | An underpaid order creates a real article entitlement |
| Fee Offer | Stripe #1849626 | One-time offer acceptance has no idempotency or accepted-state guard | Replays create multiple persisted fee-credit rows |
| Gift Card Redemption | Reverb #759247 | Check/use is not atomic for a single-use gift card | Concurrent requests create multiple wallet-credit rows |

These are three distinct learning objectives, not the limit of the Arena or MarketHub's eventual size. Further MarketHub scenarios will be added only when a distinct disclosure and root cause justify them.

## Normal business route verification

| Page / action | Route | Expected behaviour | Current evidence |
|---|---|---|---|
| Arena entry | GET / on arena.ttp.test | Explain the collection and link to available sites | CI Host-routing smoke passed |
| MarketHub home | GET / on market.ttp.test | Show featured publications and navigation | CI Host-routing and player HTTP test passed |
| Catalogue | GET /articles | List seeded publications and prices | CI player HTTP test passed |
| Article detail | GET /articles/<slug> | Show preview or entitled full content | CI verified locked buyer and entitled merchant states |
| Registration | GET/POST /register | Create a buyer account and session | Implemented; not yet separately asserted in current E2E |
| Login/logout | GET/POST /login, POST /logout | Establish and end an account session | CI merchant and secondary-buyer login passed |
| Cart | GET /cart, POST /cart/add, /cart/update, /cart/remove | Persist selected publications and quantities | CI normal and manipulated quantity paths passed |
| Checkout | POST /checkout | Check wallet balance, create order/line items/entitlements and debit wallet | CI normal rejection and successful underpaid order passed |
| Order history/receipt | GET /orders, GET /orders/<id> | Show persisted orders and line items | Player E2E created two orders; restart assertion is being corrected |
| Merchant billing | GET /billing | Show offer state and credit ledger | CI passed |
| Fee-offer acceptance | POST /billing/offers/<id>/accept | Apply support credit to the merchant ledger | CI verified sequential replay and duplicate rows |
| Wallet | GET /wallet | Show balance, gift cards and transactions | CI passed |
| Gift-card redemption | GET/POST /wallet/redeem | Validate and redeem a gift card | CI verified seven overlapping redemptions and later sequential rejection |

## Runtime and deployment boundary

- Python 3.12, Flask 3.0.3, Flask-Login 0.6.3, Flask-SQLAlchemy 3.1.1, Flask-WTF 1.2.2, Gunicorn 23.0.0.
- One image, one container, one public TCP port (8000), multiple Host-routed WSGI applications.
- One SQLite database per application; MarketHub uses WAL and a 30-second busy timeout.
- Non-root runtime user; no privileged container settings, host PID namespace, Docker socket or host filesystem mounts.
- Health: GET /healthz.

The first CI run built a 170,791,268-byte image, started both Host-routed sites and passed all three independent player-side HTTP exploit paths, normal cart/checkout checks, buyer/merchant authorization checks, and the seven-request gift-card race. The container restart and health check also passed. The final persistence assertion initially expected the phrase "Order #" on the order-list page, while the page correctly renders order numbers as linked #1/#2 entries. The assertion has been corrected to check the actual rendered list; a fresh run is still required before calling restart persistence passed.

## Build and run

~~~sh
docker build -t ttp-business-logic-arena -f labs/business-logic-arena/Dockerfile labs/business-logic-arena
docker run --rm --name business-logic-arena -p 127.0.0.1:8000:8000 ttp-business-logic-arena
~~~

Attach the target only to the isolated Lab network. Do not expose its HTTP port to the public Internet.
