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
title: 获取预订运营档案的 Flag
kind: flag
prompt: |
  提交预订运营档案阶段的完整 Flag。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 获取私有运维仓库的 Flag
kind: flag
prompt: |
  提交受保护工程资料阶段的完整 Flag。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~

~~~quiz
title: 获取 Developer 账户的 Flag
kind: flag
prompt: |
  提交开发账户阶段的完整 User Flag。
answer: "TTP{m6q2r7v4k3p5t2a6}"
match: trim
~~~

~~~quiz
title: 获取目标系统 Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段的完整 Root Flag。
answer: "TTP{z5b3n7w2c4f6h2k5}"
match: trim
~~~
