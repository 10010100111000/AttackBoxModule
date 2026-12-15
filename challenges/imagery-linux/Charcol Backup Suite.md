---
category: Linux Privilege Escalation
tags:
  - XSS
  - Command Injection
  - Path Traversal
  - Sudo
  - Cron
summary: 一套图片处理与备份工具，连接着 Web 服务和本地系统账户。
level: medium
lab: imagery
---

Image Gallery 的图片处理与备份任务由同一台 Linux 主机承载。请从公开服务开始，检查应用账户、历史备份与本地管理工具之间的信任边界，完成主机安全评估。

提交普通用户与 root 两个阶段的完整 Flag。两个阶段共用同一台靶机。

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
  检查 mark 获准执行的 Charcol 管理功能，理解应用密码重置、系统账户确认与自动任务之间的信任关系；再核对任务最终由哪个系统身份执行。
~~~
