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

OverGraph 已经为新员工预留了账户，入职手续却还没有办完。运营团队在等一份迟迟没有出现在工作区里的审核记录。

访问入口为 `http://graph.trytopwn.test/`。请在本机 `hosts` 文件中将以下域名映射到靶机 IP。

`graph.trytopwn.test`、`internal.graph.trytopwn.test`、`internal-api.graph.trytopwn.test`

~~~quiz
title: 入职消息
kind: flag
prompt: |
  提交新员工收到的入职消息中的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~
