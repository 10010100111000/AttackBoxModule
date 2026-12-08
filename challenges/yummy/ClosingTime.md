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
summary: A reservation service and its host-side operations share several trust boundaries. Complete the end-to-end review.
level: hard
lab: yummy
---

Yummy is a restaurant reservation application with customer accounts, calendar reminders and a staff reservation dashboard.

Review the service and its related host-side operations as a single cumulative exercise. Each stage has its own objective and verification value; later stages build on the access established earlier.

**Access:** HTTP and SSH. Add yummy.trytopwn.test to your hosts file, pointing it to the target IP.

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
