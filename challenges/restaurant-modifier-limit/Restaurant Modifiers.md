---
category: Web Security
tags:
  - Business Logic
summary: A kitchen ticket contains more side dishes than the menu configuration permits.
level: medium
lab: business-logic-arena
---

The kitchen team at Market Street Kitchen has reported an unusual order. A dish that should include only one side arrived with several additional selections.

Inspect the menu customisation and order workflow. Confirm whether the options selected by a customer always match the restaurant's configured limits.

**Entry point:** http://dine.ttp.test:8000/

The training account is shown on the sign-in page.

~~~quiz
title: Retrieve the kitchen ticket note
kind: flag
prompt: |
  Submit the complete Flag recorded in the kitchen ticket for the over-customised order.
answer: "TTP{m3v7q2r5d8k4p6xa}"
match: trim
~~~
