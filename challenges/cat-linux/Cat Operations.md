---
category: Linux Privilege Escalation
tags:
  - SSH
  - Linux Enumeration
  - Logs
  - Gitea
summary: 比赛网站的员工和系统管理员各自能接触哪些内部项目资料？
level: medium
lab: cat
---

摄影比赛的工作人员负责管理参赛记录，运维团队还要维护内部项目。请从比赛网站开始，核对员工与管理员各自的权限，提交 User Flag 和 Root Flag。

~~~quiz
title: 赛事工作人员的主机账户
kind: flag
prompt: |
  请提交赛事工作人员在服务器上的个人账户持有的完整 User Flag。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
~~~

~~~quiz
title: 比赛服务器的系统管理员
kind: flag
prompt: |
  请提交比赛服务器的系统管理员持有的完整 Root Flag。这里指系统管理权限，区别于网站的作品评审权限。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
~~~
