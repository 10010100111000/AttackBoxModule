---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
  - Cron
summary: "谁在照看每天生成船票的服务器？"
level: easy
lab: titanic
---

# 订票系统维护

Titanic Ocean Lines 在官网介绍船舱和航程。旅客选好舱位、填完乘客资料后，就能下载自己的船票。

~~~quiz
title: 预订档案
kind: flag
prompt: |
  提交预订运营档案中的完整 Flag。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 工程资料
kind: flag
prompt: |
  提交工程团队私有运维仓库中保存的完整 Flag。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~

~~~quiz
title: 开发者账户
kind: flag
prompt: |
  提交开发者账户持有的完整 Flag。
answer: "TTP{m6q2r7v4k3p5t2a6}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{z5b3n7w2c4f6h2k5}"
match: trim
~~~
