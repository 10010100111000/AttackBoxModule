---
category: Web Security
tags:
  - IDOR
  - Open Redirect
  - XSS
  - CSRF
summary: "运营团队在等一份迟迟没有出现的审核记录。"
level: hard
lab: overgraph
---

# 运营审核

OverGraph 的运营团队正准备交接工作。交接清单上有一项审核任务，工作区里却找不到对应的记录。请查明这项任务的审核结果。

请在 `hosts` 中将 `internal.graph.trytopwn.test` 和 `internal-api.graph.trytopwn.test` 指向靶机 IP，然后打开 `http://internal.graph.trytopwn.test/`。

~~~quiz
title: 入职消息
kind: flag
prompt: |
  提交新员工收到的入职消息中的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~

~~~quiz
title: 最终提交 · 运营审核
kind: flag
prompt: |
  提交运营团队的 Operations Review 记录中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
~~~
