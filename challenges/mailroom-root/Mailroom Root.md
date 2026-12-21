---
category: Privilege Escalation
tags:
  - Linux
  - Strace
  - KeePass
summary: "在取得 Mailroom 员工权限后，进一步评估系统内部的进程与权限隔离边界。"
level: hard
lab: mailroom
---

在已取得系统普通用户访问权限的前提下，从基础环境检查开始，排查内部账户、进程权限与敏感凭据存储边界。

访问入口：`http://<靶机IP>/`。

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交 `/root/root.txt` 中的完整 Flag。
answer: "flag{mailroom_root_tristan_4e9b7a10}"
match: trim
hint: |
  检查系统中运行的特权进程与 `ptrace_scope` 配置，排查内部管理员的凭据存储方式。
~~~
