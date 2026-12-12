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
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 比较维护程序的运行身份与它所使用资料的管理权限。
~~~
