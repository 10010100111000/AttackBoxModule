---
category: Linux Privilege Escalation
tags:
  - Cron
summary: Cronos 的定期维护任务由谁管理，实际执行权限是否合适？
level: medium
lab: cronos
---

网站团队负责更新应用，运维团队负责定期维护。请审查 Cronos 的维护任务是否符合这项分工，提交 Root Flag。

~~~quiz
title: Cronos 主机管理员
kind: flag
prompt: |
  请提交 Cronos 服务器的系统管理员持有的完整 Root Flag。
answer: "TTP{qqjt5bi3jefgdrnm}"
match: trim
hint: 对照定时任务的执行身份和被执行程序的文件权限。
~~~
