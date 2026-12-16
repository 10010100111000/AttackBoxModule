---
category: Linux Privilege Escalation
tags:
  - Web Shell
  - Sudo
  - Cron
summary: 开发团队留下的服务器即将移交。交接记录很短，维护任务却可能比预想的复杂。
level: medium
lab: bashed
---

运维部门接手了一台旧开发服务器。交接人员拍着胸口保证，服务器上的临时工具早就清理干净了，后台维护任务也“应该没什么问题”。

可惜，交接记录里没有留下任何清理凭证。你被请来确认这台机器是否真的已经准备好交接。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: Scheduled Maintenance
kind: flag
prompt: |
  提交本题对应的完整 Root Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: |
  留意主机上的日常维护工作，以及低权限账户能够影响哪些由系统执行的内容。
~~~
