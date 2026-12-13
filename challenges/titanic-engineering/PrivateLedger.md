---
category: Web Security
tags:
  - Path Traversal
summary: "除了旅客的票据，工程团队还维护着一套项目资料。"
level: easy
lab: titanic
---

# 工程资料

Titanic Ocean Lines 在官网介绍船舱和航程。旅客选好舱位、填完乘客资料后，就能下载自己的船票。

访问入口为 `http://titanic.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 预订档案
kind: flag
prompt: |
  提交预订运营档案中的完整 Flag。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 最终提交 · 工程资料
kind: flag
prompt: |
  提交工程团队私有运维仓库中保存的完整 Flag。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~
