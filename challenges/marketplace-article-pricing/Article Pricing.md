---
category: Web Security
tags:
  - Business Logic
summary: A marketplace order has been paid, but its line items do not seem to agree with the amount collected.
level: medium
lab: business-logic-arena
---

MarketHub's editorial team has noticed that some completed orders do not reconcile with the quantities recorded on their receipts. Review the ordinary catalogue, cart and checkout workflow, then determine whether the purchased publication matches the value received by the marketplace.

**Entry point:** http://market.ttp.test:8000/

The training account is shown on the sign-in page.

~~~quiz
title: Retrieve the purchased Market Intelligence Brief
kind: flag
prompt: |
  Submit the complete Flag contained in the full Market Intelligence Brief publication.
answer: "TTP{q7m2v5k4n6b3x2pd}"
match: trim
~~~
