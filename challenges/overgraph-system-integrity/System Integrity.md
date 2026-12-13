---
category: Linux Privilege Escalation
tags:
  - Memory Corruption
summary: "平台的内部组件发出了一条完整性告警。"
level: hard
lab: overgraph
---

# 系统维护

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
title: 运营审核记录
kind: flag
prompt: |
  提交私有 Operations Review 业务记录中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
~~~

~~~quiz
title: 媒体处理账户
kind: flag
prompt: |
  提交媒体处理账户持有的完整 Flag。
answer: "TTP{u7p3m6d2q5v4x7ka}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{r5z2b7n4t6c3m2qx}"
match: trim
~~~
