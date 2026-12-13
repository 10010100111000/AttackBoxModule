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
title: 新员工入职消息
kind: flag
prompt: |
  请提交当前工作区账户收到的入职消息中保存的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~

~~~quiz
title: 运营团队的内部复核记录
kind: flag
prompt: |
  请提交私有 Operations Review 记录中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
~~~
