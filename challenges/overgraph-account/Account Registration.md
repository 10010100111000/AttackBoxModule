---
category: Web Security
tags:
  - NoSQLi
  - Authentication Bypass
summary: "新员工的账户已经预留，入职登记却还没有完成。"
level: hard
lab: overgraph
---

# 入职登记

OverGraph 为新员工预留了账户。入职时，员工需要完成登记，才能进入工作区。请核对登记流程如何确认账户归属。

请在 `hosts` 中将 `internal.graph.trytopwn.test` 和 `internal-api.graph.trytopwn.test` 指向靶机 IP，然后打开 `http://internal.graph.trytopwn.test/`。

~~~quiz
title: 入职消息
kind: flag
prompt: |
  提交新员工收到的入职消息中的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~
