---
category: Web Security
tags:
  - IDOR
  - Open Redirect
  - XSS
  - CSRF
summary: The operations team is waiting for a review record that is not visible in the shared workspace.
level: hard
lab: overgraph
---

The operations team is waiting on a review record that has not appeared in the shared workspace. Start from the target's initial state, complete the employee onboarding flow, and investigate the application's employee workflows to retrieve the private Operations Review record. The account and internal service access from another Challenge are not prerequisites.

**Initial entry:** http://graph.trytopwn.test/. Map only graph.trytopwn.test to the target IP. Follow the public portal's normal links and browser requests to discover any additional service hostnames; do not assume internal portal or API hostnames in advance.

~~~quiz
title: Onboarding Reference
kind: flag
prompt: |
  提交当前账户入职消息中的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~

~~~quiz
title: Operations Review
kind: flag
prompt: |
  找到私有 Operations Review 业务记录，并提交其中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
~~~
