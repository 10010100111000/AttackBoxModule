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
title: 新员工入职消息
kind: flag
prompt: |
  请提交当前工作区账户收到的入职消息中保存的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~
