---
category: Web Security
tags:
  - SSRF
summary: A media submission has not produced the expected result, and the operations team is waiting for the next reference.
level: hard
lab: overgraph
---

A media submission is still pending, and the operations team needs the account reference associated with the next stage. Continue from the previous stage and investigate the media workflow to retrieve the next business record.

**Access:** Continue using the same target and the access established in the previous stage.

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
  提交私有 Operations Review 业务记录中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
~~~

~~~quiz
title: Media Processing
kind: flag
prompt: |
  通过媒体提交流程取得下一阶段的账户访问权限，并提交该账户保存的完整 Flag。
answer: "TTP{u7p3m6d2q5v4x7ka}"
match: trim
~~~
