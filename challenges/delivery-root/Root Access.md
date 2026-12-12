---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
summary: 一条看似普通的协作账户配置，可能连接着应用数据库与主机身份。
level: medium
lab: delivery
---

Delivery 的客服人员与主机管理员使用不同账户。请核对邮件投递业务、团队资料与系统管理权限，分别提交下方三个目标的 Flag。

~~~quiz
title: 获取内部团队的 Flag
kind: flag
prompt: |
  提交 Delivery Web 业务阶段对应的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~

~~~quiz
title: 获取普通用户的 Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{p3c7n5b2x4k6m7qd}"
match: trim
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交目标 Linux 管理员主目录中的完整 Flag。
answer: "TTP{r4t6w2j7c5n3q7ps}"
match: trim
~~~
