---
category: Web Security
tags:
  - Business Logic
summary: Loyalty points appear in an account before the corresponding order has been paid.
level: medium
lab: business-logic-arena
---

Market Street Kitchen's loyalty programme awards points for completed purchases. The accounts team has noticed that some customers receive points while their order is still awaiting payment.

Review the normal checkout, order-status and Rewards workflows. Determine whether loyalty credit is tied to the correct business event.

**Entry point:** http://dine.ttp.test:8000/

The training account is shown on the sign-in page.

~~~quiz
title: Retrieve the loyalty ledger entry
kind: flag
prompt: |
  Submit the complete Flag recorded in the loyalty ledger for the unpaid order.
answer: "TTP{b6n2x4q7m5r3d8pa}"
match: trim
~~~
