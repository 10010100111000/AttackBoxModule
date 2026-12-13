---
category: Linux Fundamentals
tags:
  - Path Traversal
  - Password Cracking
  - Credential Reuse
  - SSH
summary: "预订完成后，网站如何保管旅客提交的资料？"
level: easy
lab: titanic
---

# 订票网站

Titanic Ocean Lines 在官网介绍船舱和航程。旅客选好舱位、填完乘客资料后，就能下载自己的船票。

访问入口为 `http://titanic.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 预订档案
kind: flag
prompt: |
  提交预订档案中的完整 Flag。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 运维仓库
kind: flag
prompt: |
  提交运维仓库中的完整 Flag。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~

~~~quiz
title: 最终提交 · 开发者账户
kind: flag
prompt: |
  提交开发者账户持有的完整 Flag。
answer: "TTP{m6q2r7v4k3p5t2a6}"
match: trim
~~~
