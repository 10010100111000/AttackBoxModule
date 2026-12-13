---
category: Linux Privilege Escalation
tags:
  - SSH
  - Linux Enumeration
summary: 比赛网站和主机维护流程共用一套环境，工作人员账户与系统管理员的权限需要分别核对。
level: medium
lab: cat
---

The Best Cat Competition 的工作人员负责维护参赛资料，运维团队管理比赛网站和主机上的内部服务。请从靶机初始状态开始，独立完成主机访问与本地权限评估。

按目标提交赛事工作人员个人账户的 User Flag，以及系统管理员的 Root Flag。

~~~quiz
title: 赛事工作人员的主机账户
kind: flag
prompt: |
  请提交 Cat 主机上赛事工作人员个人账户持有的完整 User Flag。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
hint: |
  从公开业务与主机运行环境之间的身份边界入手，留意普通账户相关的可见记录与访问权限。
~~~

~~~quiz
title: 主机系统管理员
kind: flag
prompt: |
  请提交 Cat 主机系统管理员持有的完整 Root Flag。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
hint: |
  取得普通主机账户后，继续调查内部维护服务与系统级操作之间的权限关系。
~~~
