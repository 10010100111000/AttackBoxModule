# Business Logic Arena — Web application collection

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## Applications and starting point

Business Logic Arena is one Web-only Lab with multiple independent Host-routed applications in a single Linux Docker target. At this stage it contains MarketHub (creator marketplace) and Market Street Kitchen (restaurant ordering). Each application has its own Flask app, SQLite database, account sessions and ordinary business workflows.

MarketHub covers article purchases, wallet-funded checkout, merchant billing, fee credits and gift-card redemption. Market Street Kitchen covers restaurant menus, item customisation, order fulfilment, local payment settlement and loyalty rewards. Learners enter through normal HTML pages and forms, not a Flag endpoint or an exploit-only interface.

The scenarios below are reconstructed from distinct public HackerOne disclosures. They do not copy proprietary source code from Semrush, Stripe, Reverb, Zomato or Upserve. The training implementations preserve the disclosed business rule and impact while using original applications and local test data.
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN article-flag -->
## Article pricing — invalid quantities in a bulk order

The Marketplace contains a 500-word publication priced at $40 and a 1,000-word publication priced at $70. The demo wallet starts with $20. Adding one of each publication produces a $110 order, so the normal checkout rejects it for insufficient funds. This baseline confirms that the site calculates a total from the selected articles and checks that total against the persisted wallet balance.

The important boundary is the quantity of each line item. The article page presents a number input with a positive minimum, but that browser attribute is not a server-side business rule. The cart update handler accepts the submitted integer and stores it without verifying that the quantity is positive. Checkout then multiplies the stored quantity by the server-side unit price.

The Semrush disclosure #771694 describes this same arithmetic defect. Its two article products were priced at $40 and $70. Four of the first product and negative two of the second produce:

~~~text
4 × $40 + (-2 × $70) = $20
~~~

In MarketHub, change the cart quantities to those values and submit the ordinary checkout form. The order is accepted for the $20 wallet balance. The positive line creates an entitlement to the 500-word Market Intelligence Brief; the negative line is retained in the receipt but does not create a negative entitlement. Opening the purchased publication renders its complete body, including the first Flag.

The underlying issue is not a front-end display mismatch. The server accepts a quantity outside the valid domain of a purchasable line item and then uses it in financial arithmetic. A correct implementation must validate each quantity as a positive bounded integer at the server-side order boundary, recalculate prices from trusted catalogue records and reject the order before committing any order or wallet changes. An HTML minimum attribute alone cannot enforce this rule.

Reference: [Semrush HackerOne report #771694](https://hackerone.com/reports/771694).
<!-- TTP-WRITEUP:STAGE:END article-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN billing-flag -->
## Fee offers — replaying a one-time operation

The merchant Billing page displays a support-issued $20,000 processing-fee discount. Its normal workflow has one action: accept the offer. After the first successful submission, the page changes to show that the offer has been accepted. That interface state is not proof that the server will reject a second request.

The handler verifies that the offer belongs to the authenticated merchant, creates a fee-credit ledger row and marks the offer as accepted. It does not reject an already accepted offer and does not enforce a unique credit for the offer. Replaying the same authenticated form request therefore creates another independent credit.

This reproduces the key distinction in Stripe report #1849626. The report initially looked like a race, but the disclosure notes that repeated requests could succeed without concurrency. The core defect is missing idempotency and one-time state enforcement; simultaneous requests are not required.

Accept the offer once, then replay the same authenticated request twice. The persisted ledger now contains three $20,000 fee-credit rows. Once the credit total exceeds the original offer amount, the normal quarterly reconciliation record becomes visible and contains the second Flag.

A correct implementation should claim the offer and insert its credit in one database transaction. A conditional state transition from accepted=false must affect exactly one row before a credit is created. A unique constraint on the merchant/offer pair provides a second line of defence. Hiding the button after the first acceptance improves the interface but does not stop request replay.

Reference: [Stripe HackerOne report #1849626](https://hackerone.com/reports/1849626) and [HackerOne's official analysis](https://www.hackerone.com/blog/how-business-logic-vulnerability-led-unlimited-discount-redemption).
<!-- TTP-WRITEUP:STAGE:END billing-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN gift-card-flag -->
## Gift cards — concurrent redemption of a single-use token

The Wallet page lists a $25 gift card that belongs to the signed-in merchant account. Its normal redemption flow checks that the card belongs to the current user and has not already been redeemed, then adds the card value to the wallet and records the redemption time. A later sequential attempt is rejected.

The defect is a separation between checking the unused state and changing it. The application reads the card, closes the read session and waits before creating the wallet credit and marking the card as redeemed. It does not atomically claim the card and does not recheck its state after the wait. Several requests can therefore observe the same unused state before any one of them records the redemption.

Reverb report #759247 describes this class of race: a single $25 gift card was redeemed seven times, producing $175 in additional store credit. In MarketHub, submit the same valid redemption form concurrently seven times. The Wallet ledger records seven distinct $25 transactions. The initial $20 wallet credit was spent in the article-pricing stage, so the resulting balance is $175. Use the normal Marketplace and checkout flow to buy the $150 Studio Vault Collection. Its purchased body contains the third Flag. A later sequential redemption attempt is rejected.

This is a time-of-check to time-of-use (TOCTOU) race. The correct design makes the single-use claim and wallet credit atomic. For example, update the card only where redeemed_at is NULL, verify exactly one row changed, and create the credit in the same transaction. A unique transaction constraint keyed by the gift-card ID is an additional safeguard. The card must never be credited unless the atomic claim succeeds.

Reference: [Reverb HackerOne report #759247](https://hackerone.com/reports/759247).
<!-- TTP-WRITEUP:STAGE:END gift-card-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN restaurant-loyalty-flag -->
## Loyalty rewards — points credited before cash-on-delivery settlement

Market Street Kitchen awards loyalty points for orders that enter the processing state. The Rewards page shows the current balance and a ledger of points earned and redeemed. At checkout, customers can choose a local test-card payment or cash on delivery. A cash-on-delivery order is marked as processing while its payment status remains pending.

The Automattic/WooCommerce report #592803 describes a points-and-rewards plugin that treated Processing as evidence that an order had been paid. Cash on Delivery also moved new orders to Processing, so the plugin credited reward points before the customer had paid. Those points were immediately available to spend on later orders.

Place a Market Street Kitchen order using cash on delivery. The order history shows processing while payment remains pending, but the Rewards ledger already contains points for that order. The ledger entry includes the third restaurant Flag. Use the available points as a discount on a subsequent card-paid order to confirm that the premature reward credit is spendable.

A correct design must base reward issuance on a verified settlement event, not on a generic order status that can also represent unpaid payment methods. The reward ledger should record the settlement reference and enforce one reward grant per eligible order. Pending, failed, cancelled and refunded orders must have explicit reward reversal or hold rules.

Reference: [Automattic HackerOne report #592803](https://hackerone.com/reports/592803).
<!-- TTP-WRITEUP:STAGE:END restaurant-loyalty-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN restaurant-modifier-flag -->
## Menu customisation — server-side modifier limits

The Chef's Sharing Platter allows a customer to choose one side. The item page uses client-side JavaScript to enforce that limit: selecting another side unchecks the previous choice and displays a message. The cart and kitchen workflow then persist the chosen modifier names as part of the order.

The Upserve report #361960 describes a closely matching issue. Its ordering application restricted the number of sides/modifiers in the browser, but the server did not validate the number submitted in the order. The researcher was able to submit three sides for a dish configured to allow only one, and the order was accepted.

In Market Street Kitchen, add the Chef's Sharing Platter and submit three distinct side IDs in the normal form request. The server persists all three selections, creates the order line and includes all selected sides in the kitchen ticket. The kitchen ticket note contains the second restaurant Flag.

The root cause is not merely that a browser checkbox can be manipulated. The server trusts the submitted modifier list without checking that every modifier belongs to the selected menu item, that IDs are unique, and that the count does not exceed the item's configured maximum. A correct implementation validates all three conditions before computing the price or creating the order.

Reference: [Upserve HackerOne report #361960](https://hackerone.com/reports/361960).
<!-- TTP-WRITEUP:STAGE:END restaurant-modifier-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN restaurant-fractional-flag -->
## Restaurant quantities — fractional units in a food order

Market Street Kitchen lists Royal Chicken Biryani at $99.00. The menu page presents a quantity field with a minimum of one and a whole-number step, matching the restaurant's intended unit-based ordering rule. The server, however, stores the submitted quantity as a decimal string and uses that value directly when calculating the order total.

The Zomato report #403783 describes a similar failure in an online food-ordering flow. The researcher changed a dish quantity to a fraction; the application recalculated the order at a fraction of the expected price and still allowed fulfilment. The report explains that a 0.1 quantity could reduce a ₹99 item to ₹9.90, and a larger fractional quantity was successfully delivered.

In Market Street Kitchen, add Royal Chicken Biryani and submit a quantity of 0.1. The server calculates a $9.90 order, marks the local card payment as settled and the order as completed, then creates an ordinary delivery handoff record. The handoff note contains the first restaurant Flag. This is not a front-end display-only issue: the persisted order quantity and charged amount both reflect the fractional value.

A correct implementation must validate quantity as a positive integer within the permitted per-item range on the server, and must repeat that validation at checkout rather than trusting the cart's stored values. If the business sells weighted goods, it should explicitly model weight units and pricing precision instead of accepting arbitrary fractional quantities in a unit-count field.

Reference: [Zomato HackerOne report #403783](https://hackerone.com/reports/403783).
<!-- TTP-WRITEUP:STAGE:END restaurant-fractional-flag -->
