---
category: Linux Privilege Escalation
tags:
  - Path Traversal
  - JWT
  - SQLi
  - Cron
  - SSH
  - Credential Reuse
  - Sudo
summary: "从客人订位到员工安排接待，餐厅如何管理预约？"
level: hard
lab: yummy
---

# 餐厅运营

Yummy 的客人可以在线预订餐桌，登录后查看预约详情。餐厅员工根据这些记录安排接待。

访问入口为 `http://<靶机IP>/`。

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
~~~
