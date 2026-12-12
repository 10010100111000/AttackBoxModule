---
category: Web Security
tags:
  - NoSQLi
  - Authentication Bypass
summary: 新员工的入职流程未能正常结束，请核对工作区账户。
level: hard
lab: overgraph
---

一名新员工未能完成工作区开户。请核对入职流程，提交该账户的入职消息中保存的标识。

**访问说明**　请在 hosts 文件中将 graph.trytopwn.test、internal.graph.trytopwn.test 和 internal-api.graph.trytopwn.test 映射到目标 IP。网站使用 HTTP，端口为 80。

~~~quiz
title: Onboarding Reference
kind: flag
prompt: |
  完成当前账户的注册，并从该账户收到的业务消息中取得完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~
