---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Cron
summary: 从图像服务入口继续，恢复本机账户并调查特权备份工具的定时任务管理，最终取得 Root。
level: medium
lab: imagery
---

# Charcol Backup Suite

图像服务只是这台主机的一部分。本机还运行着一套自定义备份工具，负责管理加密归档和自动化任务。继续调查本机账户、SSH 访问和特权程序之间的关系。

**连接方式：** 将靶机 IP 与主机名 `imagery.lab` 写入本地 hosts 文件。先从 `http://imagery.lab:8000` 开始，后续 SSH 使用相同主机名。

**目标：** 重现 Web 入口，恢复普通本机账户，然后分析备份工具的密码重置与自动任务功能，跨越真实的权限边界，取得 User Flag 和 Root Flag。

~~~quiz
title: User Flag
kind: flag
prompt: |
  恢复本机普通账户并提交其 User Flag。
answer: "TTP{f46lfaxuu6ixli6d}"
match: trim
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  从普通本机账户出发，利用备份工具与定时任务之间的权限边界，提交 Root Flag。
answer: "TTP{fnucmoxulklmboxa}"
match: trim
~~~
