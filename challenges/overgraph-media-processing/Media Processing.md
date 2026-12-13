---
category: Web Security
tags:
  - SSRF
summary: "一份媒体素材一直处于待处理状态。"
level: hard
lab: overgraph
---

# 媒体处理

OverGraph 的运营人员在工作区提交媒体素材，等待系统处理。一份素材迟迟没有处理完，请查明这份任务的处理情况。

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
title: 运营审核
kind: flag
prompt: |
  提交运营团队的 Operations Review 记录中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
~~~

~~~quiz
title: 最终提交 · 媒体处理账户
kind: flag
prompt: |
  提交负责处理媒体素材的账户的完整 Flag。
answer: "TTP{u7p3m6d2q5v4x7ka}"
match: trim
~~~
