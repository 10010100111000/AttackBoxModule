---
category: Web Security
tags:
  - IDOR
  - Business Logic
summary: A supplier's stock catalogue should not be interchangeable with another company's inventory.
level: medium
lab: ledger
---

Ledger allows sellers to create invoices from their own product catalogues. Finance is investigating unexpected line items appearing in invoices created by other sellers.

Find the restricted inventory record through the normal invoice workflow. The earlier archive objective is included as a prerequisite.

~~~quiz
title: Retrieve the finance invoice Flag
kind: flag
prompt: |
  Submit the complete Flag stored in the private finance invoice record.
answer: "TTP{owjzi6bww373wfuq}"
match: trim
~~~

~~~quiz
title: Retrieve the stock transfer Flag
kind: flag
prompt: |
  Submit the complete Flag exposed by the cross-company inventory reference.
answer: "TTP{n3g2xa4mc45o7ajl}"
match: trim
~~~
