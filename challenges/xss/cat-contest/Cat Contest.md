---
summary: A public cat competition accepts community entries and sends selected submissions to an administrator for review.
level: medium
lab: cat
category: Web Security
tags:
  - XSS
  - SQLi
---

The Best Cat Competition is accepting new entries. Register an account, submit a cat for review, and investigate how the competition records accepted entries.

**Access:** http://cat.trytopwn.test/

Add the target IP and cat.trytopwn.test to your hosts file before opening the site.

~~~quiz
title: Competition Web Flag
kind: flag
prompt: |
  Retrieve and submit the complete Flag held by the competition's Web environment.
answer: "TTP{cat_web_placeholder}"
match: trim
~~~
