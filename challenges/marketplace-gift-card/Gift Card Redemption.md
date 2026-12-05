---
category: Web Security
tags:
  - Business Logic
  - Race Conditions
summary: A gift card was redeemed once, yet the wallet ledger contains an unexpected number of credits.
level: hard
lab: business-logic-arena
---

MarketHub Customer Support has received a complaint about a gift card redemption. The customer insists that only one card was received, but the wallet history shows an unexplained balance change.

Start with the normal Wallet redemption workflow and confirm whether the resulting balance can be used to purchase a restricted publication.

**Entry point:** http://market.ttp.test:8000/

The training account is shown on the sign-in page.

~~~quiz
title: Retrieve the purchased Studio Vault Collection
kind: flag
prompt: |
  Submit the complete Flag contained in the purchased Studio Vault Collection.
answer: "TTP{p6x3m2q7v4n5c6ra}"
match: trim
~~~
