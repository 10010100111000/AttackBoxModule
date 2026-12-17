---
category: Linux Privilege Escalation
tags:
  - XSS
  - Command Injection
  - Path Traversal
  - Password Cracking
  - Credential Reuse
  - Sudo
  - Cron
summary: 一套图片处理与备份工具，连接着 Web 服务和本地系统账户。
level: medium
lab: imagery
---

Image Gallery 的图片处理与备份任务由同一台 Linux 主机承载。沿着图片审核、文件处理与本地维护流程，检查应用账户、历史备份和系统管理工具之间的信任边界，最终取得目标系统的 root 权限。

~~~quiz
title: 管理员审阅记录
kind: flag
prompt: |
  提交通过管理员报告审阅流程取得的完整 Web Flag。
answer: "TTP{c5e4z3nfgwi6oa2y}"
match: trim
hint: |
  从用户提交的问题报告开始，留意审核浏览器打开报告时的会话身份，以及报告正文在审阅页面中的处理方式。
~~~

~~~quiz
title: 取得本地普通用户的 Flag
kind: flag
prompt: |
  取得主机上的普通用户访问权限后，提交该用户的完整 Flag。
answer: "TTP{f46lfaxuu6ixli6d}"
match: trim
hint: |
  从备份文件与应用账户数据入手，确认备份是否可读取、是否经过加密，以及其中的账户信息能否用于本地身份切换。
~~~

~~~quiz
title: 取得 root 的 Flag
kind: flag
prompt: |
  完成 Linux 本地权限提升并取得 root 权限，提交 Root Flag。
answer: "TTP{fnucmoxulklmboxa}"
match: trim
hint: |
  留意 mark 获准使用的维护工具，以及该工具如何管理需要高权限执行的自动化任务；确认这些任务最终以什么身份运行。
~~~
