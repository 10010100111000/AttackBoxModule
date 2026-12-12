---
category: Web Security
tags:
  - IDOR
  - Open Redirect
  - XSS
  - CSRF
summary: 共享工作区缺少一份运营复核记录。
level: hard
lab: overgraph
---

运营团队在共享工作区找不到应归档的复核资料。请核对员工账户和运营记录的访问范围，分别提交入职和运营复核两项标识。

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
