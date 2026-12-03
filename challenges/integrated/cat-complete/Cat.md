---
summary: Assess the cat competition from its public submission workflow through staff access and the internal project-review service.
level: hard
lab: cat
category: Web Security
tags:
  - XSS
  - SQLi
  - SSH
---

The Best Cat Competition has invited an external security review. Begin with its public registration and submission workflow, then follow the evidence into staff operations and the internal project-review service.

**Access:** http://cat.trytopwn.test/

Add the target IP and cat.trytopwn.test to your hosts file before opening the site.

~~~quiz
title: Cat — Web Flag
kind: flag
prompt: |
  Retrieve and submit the complete Web Flag from the competition application.
answer: "TTP{cat_web_placeholder}"
match: trim
~~~

~~~quiz
title: Cat — User Flag
kind: flag
prompt: |
  Continue the assessment and submit the complete User Flag.
answer: "TTP{cat_user_placeholder}"
match: trim
~~~

~~~quiz
title: Cat — Root Flag
kind: flag
prompt: |
  Complete the internal project-review assessment and submit the complete Root Flag.
answer: "TTP{cat_root_placeholder}"
match: trim
~~~
