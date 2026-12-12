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
title: Staff User Flag
kind: flag
prompt: |
  通过数据库凭据与系统日志调查，取得 Axel 的 SSH 访问权限并提交 User Flag。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
~~~

~~~quiz
title: Internal Review Root Flag
kind: flag
prompt: |
  调查内部 Gitea 项目与管理员浏览器的审核流程，取得 root 权限并提交 Root Flag。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
~~~
