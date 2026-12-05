---
category: Web Security
tags:
  - Business Logic
summary: A restaurant order is accepted, but the recorded item quantity and charged amount do not appear to match.
level: medium
lab: business-logic-arena
---

Market Street Kitchen has received a customer complaint about an order receipt. The amount charged is lower than expected, while the kitchen's fulfilment record still shows the dish as prepared and delivered.

Review the ordinary menu, cart and checkout workflow and determine whether the item quantity is being handled consistently.

**Entry point:** http://dine.ttp.test:8000/

The training account is shown on the sign-in page.

~~~quiz
title: Retrieve the delivery handoff record
kind: flag
prompt: |
  Submit the complete Flag recorded in the delivery handoff note for the purchased dish.
answer: "TTP{r5d8m2k7v4p6x3qa}"
match: trim
~~~
