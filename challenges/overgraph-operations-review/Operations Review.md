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

新员工的入职手续还没办完。OverGraph 已经为他预留了账户，运营团队还在等工作区里的审核记录。

访问入口为 `http://graph.trytopwn.test/`。请在本机 `hosts` 文件中将以下域名映射到靶机 IP。

`graph.trytopwn.test`、`internal.graph.trytopwn.test`、`internal-api.graph.trytopwn.test`

~~~quiz
title: 入职消息
kind: flag
prompt: |
  提交当前账户入职消息中的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~

~~~quiz
title: 最终提交 · 运营审核记录
kind: flag
prompt: |
  提交运营审核记录中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
~~~
