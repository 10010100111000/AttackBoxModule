---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 系统维护工具为普通用户提供便利，其执行权限是否符合运维职责？
level: medium
lab: htb-headless
---

Headless 的值班人员负责例行系统检查。请评估检查工具授予的权限是否符合值班职责，提交系统管理员的 Flag。

~~~quiz
title: 支持门户的系统管理员
kind: flag
prompt: |
  请提交 Headless 服务器的系统管理员持有的完整 Root Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 比较维护程序的运行身份与它所使用资料的管理权限。
~~~
