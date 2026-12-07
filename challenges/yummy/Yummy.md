---
category: Web Security
tags:
  - Path Traversal
  - JWT
  - SQL Injection
  - MySQL
  - Linux Privilege Escalation
summary: A restaurant reservation platform exposes a chain of trust-boundary failures from calendar export to database file writes and scheduled service execution.
level: hard
lab: yummy
---

Yummy is a restaurant reservation application with customer accounts, calendar reminders and a staff reservation dashboard.

Work through the four stages on this single target. The flags are cumulative, but each stage has its own objective and verification value.

**Access:** HTTP and SSH. Add `yummy.trytopwn.test` to your hosts file, pointing it to the target IP.

~~~quiz
title: 获取 Web Flag
kind: flag
prompt: |
  通过预约日历导出功能读取 Web Flag，并提交完整内容。
answer: "TTP{0f74e091d09bb951}"
match: trim
~~~

~~~quiz
title: 获取 MySQL Flag
kind: flag
prompt: |
  利用管理员预订管理功能中的 SQL 注入和数据库文件写入边界，取得 MySQL 服务身份下的 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
~~~

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  从 Mercurial 历史恢复 QA 凭证，登录 SSH 并提交普通用户 Flag。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  利用 dev 用户的 sudo rsync 权限边界获得 root，并提交最终 Flag。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
~~~
