---
category: Web Security
tags:
  - IDOR
  - Access Control
summary: A finance team says its invoices are private. Verify that the archive respects company boundaries.
level: easy
lab: ledger
---

You have been given access to Ledger as a seller so you can review the invoicing workflow. Finance has reported that some archived records may be visible outside their intended account.

Review the invoice archive and submit the Flag associated with the finance record.

**Access:** HTTP on port 8000.

~~~quiz
title: Retrieve the finance invoice Flag
kind: flag
prompt: |
  Submit the complete Flag stored in the private finance invoice record.
answer: "TTP{owjzi6bww373wfuq}"
match: trim
~~~
