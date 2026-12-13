---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
  - Cron
summary: Titanic 的预订系统、工程资料和主机维护任务由不同岗位负责。
level: easy
lab: titanic
---

Titanic Ocean Lines 需要核对从预订业务到日常维护的权限分工。请分别提交预订档案、私有工程资料、开发账户和系统管理员的 Flag。

~~~quiz
title: 船票预订运营档案
kind: flag
prompt: |
  请提交 Titanic Ocean Lines 预订运营档案中保存的完整 Flag。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 私有工程仓库
kind: flag
prompt: |
  请提交工程团队私有仓库中保存的完整 Flag。预订档案中的标记属于另一项记录。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~

~~~quiz
title: 开发人员的主机账户
kind: flag
prompt: |
  请提交开发人员在 Titanic 主机上的个人账户持有的完整 User Flag。
answer: "TTP{m6q2r7v4k3p5t2a6}"
match: trim
~~~

~~~quiz
title: 预订服务器的系统管理员
kind: flag
prompt: |
  请提交 Titanic 主机系统管理员持有的完整 Root Flag。
answer: "TTP{z5b3n7w2c4f6h2k5}"
match: trim
~~~
