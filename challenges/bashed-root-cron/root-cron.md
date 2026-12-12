---
category: Linux Privilege Escalation
tags:
  - Cron
summary: 网站维护脚本定期运行。谁可以改动它们，又由谁负责执行？
level: medium
lab: bashed
---

Bashed 的运维团队定期执行网站维护任务。开发人员负责更新脚本，管理员负责安排任务。

请独立评估这套维护流程，提交系统管理员的 Root Flag。

~~~quiz
title: Scheduled Maintenance
kind: flag
prompt: |
  调查当前账户能够影响的脚本与后台维护任务，取得 root 权限并提交 Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: 区分脚本的修改权限与脚本实际运行时的身份。
~~~
