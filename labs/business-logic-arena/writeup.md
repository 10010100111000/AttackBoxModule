# Business Logic Arena — MarketHub

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## Application and starting point

MarketHub is the first application in the Business Logic Arena collection. It is an original creator marketplace with a public publication catalogue, buyer accounts, a persistent shopping cart, wallet-funded checkout, order receipts, merchant billing and gift-card redemption. The target uses Flask sessions and SQLite-backed business records. The learner enters through the normal public site and uses the seeded merchant/buyer account displayed on the sign-in page.

The three stages below are based on distinct public disclosures. The training application reconstructs their business rules and outcomes; it does not copy private source code from Semrush, Stripe or Reverb. In particular, the fee-offer case is a replay/idempotency defect that works sequentially, while gift-card redemption is a separate check/use race that requires overlapping requests.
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
