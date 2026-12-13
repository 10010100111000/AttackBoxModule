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
title: 内部团队的消息记录
kind: flag
prompt: |
  请提交 Delivery 内部团队消息中保存的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~

~~~quiz
title: 邮件服务器的普通用户
kind: flag
prompt: |
  请提交 Delivery 主机上普通用户个人账户持有的完整 Flag。
answer: "TTP{p3c7n5b2x4k6m7qd}"
match: trim
~~~

~~~quiz
title: 邮件服务器的系统管理员
kind: flag
prompt: |
  请提交 Delivery 服务器的系统管理员保管的完整 Root Flag。
answer: "TTP{r4t6w2j7c5n3q7ps}"
match: trim
~~~
