---
category: Web Security
tags:
  - Business Logic
summary: A merchant support adjustment appears to have been applied more than once in the billing ledger.
level: medium
lab: business-logic-arena
---

MarketHub Support has approved a one-time processing-fee discount for your merchant account. The billing team has since noticed that the account ledger does not match the original support decision.

Review the ordinary merchant billing workflow and determine what the quarterly reconciliation record says.

**Entry point:** http://market.ttp.test:8000/

The training account is shown on the sign-in page.

~~~quiz
title: Retrieve the quarterly fee-credit reconciliation Flag
kind: flag
prompt: |
  Submit the complete Flag recorded in the merchant's quarterly fee-credit reconciliation.
answer: "TTP{c4r7n2v5m6q3b7pk}"
match: trim
~~~
