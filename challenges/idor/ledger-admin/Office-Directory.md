---
category: Web Security
tags:
  - Access Control
  - IDOR
summary: An internal office directory contains information that ordinary sellers should not see.
level: medium
lab: ledger
---

The Ledger operations team uses a private directory to maintain seller records. You have a standard seller account, not an administrator account. Determine whether the application enforces that distinction consistently.

This challenge includes the earlier invoice and inventory objectives.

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

~~~quiz
title: Retrieve the office directory Flag
kind: flag
prompt: |
  Submit the complete Flag stored in the confidential office directory record.
answer: "TTP{4htncgwk6ipujbdv}"
match: trim
~~~
