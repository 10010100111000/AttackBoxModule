---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
  - Cron
summary: 开发环境仍有一项尚未完成的主机维护审查。
level: easy
lab: titanic
---

Titanic Ocean Lines 的开发环境包含预订服务、工程工作空间和一项定期执行的维护任务。请从已有的开发账户访问开始，检查账户、可写工作区与系统维护流程之间的信任边界，完成整条主机权限审查。

**访问入口：** http://titanic.trytopwn.test/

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
