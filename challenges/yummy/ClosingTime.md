---
category: Linux Privilege Escalation
tags:
  - Path Traversal
  - JWT
  - SQLi
  - Credential Reuse
  - SSH
  - Sudo
  - Cron
summary: Yummy 的订餐平台与后台维护流程是否妥善隔离？
level: hard
lab: yummy
---

Yummy 提供餐厅预订、日历提醒和员工管理功能。请核对预订服务、数据库、普通用户和系统管理员的权限，分别提交四项 Flag。

~~~quiz
title: 获取 Web Flag
kind: flag
prompt: |
  提交预订服务 Web 阶段的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
~~~

~~~quiz
title: 获取 MySQL Flag
kind: flag
prompt: |
  提交数据库服务阶段的完整 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
~~~

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  提交普通主机账户阶段的完整 Flag。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段的完整 Flag。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
~~~
