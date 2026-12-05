# Business Logic Arena

**Overall Lab status: in progress.** This is one Web-only Linux Docker target designed to host multiple independent business applications. Two applications are currently implemented: MarketHub and Market Street Kitchen. The Arena will continue to expand as more report-backed sites and business workflows are completed.

## Application inventory

| Hostname | Application | Business scope | Status |
|---|---|---|---|
| arena.ttp.test | Arena landing page | Collection entry point and navigation | Implemented |
| market.ttp.test | MarketHub | Creator articles, buyer cart, wallet checkout, orders, merchant billing, fee credits and gift cards | Implemented; 3 Challenges |
| dine.ttp.test | Market Street Kitchen | Restaurant menu, customisation, checkout, order fulfilment and loyalty rewards | Implemented; 3 Challenges |

Planned next sites include payment services, SaaS subscriptions, booking/mobility, team/approval and digital marketplace services. They will appear here only after their normal business workflows are implemented and tested.

All hostnames resolve to the same target IP. Add arena.ttp.test, market.ttp.test and dine.ttp.test to the learner's hosts file. The public service listens on TCP/8000:
- http://arena.ttp.test:8000/
- http://market.ttp.test:8000/
- http://dine.ttp.test:8000/

## Research and source fidelity

MarketHub and Market Street Kitchen are original TryToPwn training applications reconstructed from public HackerOne disclosures. They do not copy proprietary source code from Semrush, Stripe, Reverb, Zomato or Upserve, do not contact those services, and do not claim to reproduce their private implementations. The applications use real database-backed business records and normal HTML forms. Each Challenge changes an actual order, entitlement, wallet, kitchen ticket or loyalty ledger record.

### MarketHub

- [Semrush #771694](https://hackerone.com/reports/771694): negative article quantities affect server-side order arithmetic.
- [Stripe #1849626](https://hackerone.com/reports/1849626): replaying a one-time fee offer creates repeated fee credits; concurrency is not required.
- [Reverb #759247](https://hackerone.com/reports/759247): concurrent redemption of one gift card credits the wallet more than once.

### Market Street Kitchen

- [Zomato #403783](https://hackerone.com/reports/403783): fractional item quantities reduce the order amount while fulfilment can still proceed.
- [Upserve #361960](https://hackerone.com/reports/361960): client-side modifier limits are not enforced by the server.
- [Automattic #592803](https://hackerone.com/reports/592803): cash-on-delivery orders earn loyalty points before payment settlement.

## Demo accounts and initial state

MarketHub:
- Merchant/buyer: mira@markethub.test / market2026.
- Secondary buyer: noah@market.test / noah-market-2026.
- Wallet starts with $20.00; one $25 gift card and one $20,000 fee offer are present.

Market Street Kitchen:
- Customer: sam@marketkitchen.test / kitchen2026.
- Secondary customer: lee@marketkitchen.test / lee-kitchen-2026.
- Menu includes Royal Chicken Biryani ($99), Chef's Sharing Platter ($25), Grilled Chicken Bowl ($30) and Seasonal Vegetable Bowl ($18).

Runtime databases:
- /var/lib/business-logic-arena/markethub.sqlite3
- /var/lib/business-logic-arena/restaurant.sqlite3

## Challenge inventory

| Application | Challenge | Report | Root cause |
|---|---|---|---|
| MarketHub | Article Pricing | Semrush #771694 | Negative quantity accepted in order arithmetic |
| MarketHub | Fee Offer | Stripe #1849626 | Missing one-time operation idempotency |
| MarketHub | Gift Card Redemption | Reverb #759247 | Non-atomic single-use redemption |
| Market Street Kitchen | Restaurant Quantity | Zomato #403783 | Fractional quantity accepted for unit-based order |
| Market Street Kitchen | Restaurant Modifiers | Upserve #361960 | Server does not enforce modifier count |
| Market Street Kitchen | Restaurant Loyalty | Automattic #592803 | Rewards issued on processing before payment settlement |

These six are the first two applications, not the size limit of the Arena. More sites and distinct business logic mechanisms will be added after report verification and implementation.

## Normal business workflows

MarketHub:
- Public home and catalogue, account registration/login/logout.
- Article detail and purchase entitlement.
- Cart add/update/remove, wallet-funded checkout, order history and receipt.
- Merchant billing, one-time fee offer and fee-credit ledger.
- Wallet, gift-card display, redemption and transaction history.

Market Street Kitchen:
- Public restaurant home and menu catalogue.
- Menu item details, quantity and side customisation.
- Cart add/update/remove, local test-card and cash-on-delivery checkout.
- Order history, order receipt, fulfilment/kitchen notes.
- Rewards balance, activity ledger and points redemption.

## Runtime and deployment boundary

- Python 3.12, Flask 3.0.3, Flask-Login 0.6.3, Flask-SQLAlchemy 3.1.1, Flask-WTF 1.2.2, Gunicorn 23.0.0.
- One image, one container, one public TCP port (8000), multiple Host-routed WSGI applications.
- One SQLite database per application; both use WAL and a 30-second busy timeout.
- Non-root runtime user; no privileged container settings, host PID namespace, Docker socket or host filesystem mounts.
- Health: GET /healthz.
- Payment methods are local deterministic training settlement only; no external payment provider is contacted.

## Build and run

~~~sh
docker build -t ttp-business-logic-arena -f labs/business-logic-arena/Dockerfile labs/business-logic-arena
docker run --rm --name business-logic-arena -p 127.0.0.1:8000:8000 ttp-business-logic-arena
~~~

Attach the target only to the isolated Lab network. Do not expose its HTTP port to the public Internet.
