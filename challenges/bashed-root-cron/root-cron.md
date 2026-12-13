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
title: 网站服务器的系统管理员
kind: flag
prompt: |
  请提交 Bashed 主机系统管理员持有的完整 Root Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: 区分脚本的修改权限与脚本实际运行时的身份。
~~~
