# Business Logic Arena

**Status: first application in progress.** The Lab is designed as a single Linux Docker target that will host multiple independent Web applications. MarketHub is the first application; additional sites will be added to this same Lab and image. This README does not claim that the full planned collection is complete.

## Current application inventory

| Hostname | Application | Current scope |
|---|---|---|
| \`arena.ttp.test\` | Arena landing page | Collection entry point |
| \`market.ttp.test\` | MarketHub | Creator articles, accounts, cart, wallet checkout, orders, merchant billing, fee credits and gift cards |

Planned next sites are restaurant ordering, payments/wallet, SaaS subscription, booking/mobility, team/approval and creator/digital marketplace. They are not represented as available until their normal business workflows are implemented and tested.

All current hostnames resolve to the same target IP. For local testing, add \`arena.ttp.test\` and \`market.ttp.test\` to the learner's hosts file. The service listens on TCP/8000; use \`http://arena.ttp.test:8000/\` and \`http://market.ttp.test:8000/\`.

## MarketHub source and fidelity

MarketHub is an original Flask/SQLite training application reconstructed from disclosed HackerOne business outcomes. It does not copy proprietary Stripe, Semrush or Reverb source code, contact those services, or claim to reproduce their private implementation.

- [Semrush HackerOne #771694](https://hackerone.com/reports/771694): negative article quantities affect server-side order arithmetic.
- [Stripe HackerOne #1849626](https://hackerone.com/reports/1849626): repeated acceptance of a one-time fee offer creates repeated fee credits; concurrency is not required.
- [Reverb HackerOne #759247](https://hackerone.com/reports/759247): concurrent redemption of one gift card credits the wallet more than once.
- [HackerOne's Stripe analysis](https://www.hackerone.com/blog/how-business-logic-vulnerability-led-unlimited-discount-redemption).

The application uses real SQLAlchemy records and normal HTML forms. The public catalogue, registration/login/logout, shopping cart, quantity editing/removal, wallet-funded checkout, order history/receipts, merchant billing, fee-credit ledger and gift-card redemption are database-backed. Full article content is available only after an entitlement exists or the article is free.

## Demo accounts and initial state

- Merchant/buyer: \`mira@markethub.test / market2026\`.
- Secondary buyer for negative authorization tests: \`noah@market.test / noah-market-2026\`.
- Mira's wallet begins with $20.00.
- One $25.00 gift card is shown on the Wallet page.
- One $20,000 fee offer is shown on the Billing page.
- Runtime database: \`/var/lib/business-logic-arena/markethub.sqlite3\`.

## Current MarketHub Challenge plan

| Challenge | Report | Intended business consequence |
|---|---|---|
| Article Pricing | Semrush #771694 | An order with a negative line quantity is accepted at a reduced total and grants a legitimate article entitlement |
| Fee Offer | Stripe #1849626 | Replaying a one-time acceptance creates multiple persisted fee-credit rows |
| Gift Card Redemption | Reverb #759247 | Concurrent requests create multiple wallet-credit rows from one single-use card |

These three are the first MarketHub slice, not the size limit for the Arena. Further MarketHub scenarios will be added only when a distinct report and root cause justify them.

## Runtime

- Python 3.12, Flask 3.0.3, Flask-Login 0.6.3, Flask-SQLAlchemy 3.1.1, Flask-WTF 1.2.2, Gunicorn 23.0.0.
- One image, one container, one public TCP port (8000), multiple Host-routed WSGI applications.
- One SQLite database per application; MarketHub uses WAL and a 30-second busy timeout.
- Non-root runtime user; no privileged container settings, host PID namespace, Docker socket or host filesystem mounts.
- Health: \`GET /healthz\`.

## Build and run

~~~sh
docker build -t ttp-business-logic-arena -f labs/business-logic-arena/Dockerfile labs/business-logic-arena
docker run --rm --name business-logic-arena -p 127.0.0.1:8000:8000 ttp-business-logic-arena
~~~

The player target must be attached only to the isolated Lab network. Do not expose its HTTP port to the public Internet.
