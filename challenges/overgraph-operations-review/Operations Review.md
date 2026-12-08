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

The operations team is waiting on a review record that has not appeared in the shared workspace. Continue from the account you established earlier. Investigate the application's employee workflows and retrieve the private Operations Review record.

**Access:** Continue using the same target and the account established in the previous stage.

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
