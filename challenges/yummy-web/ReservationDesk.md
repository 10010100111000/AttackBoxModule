---
category: Web Security
tags:
  - Path Traversal
  - JWT
  - SQLi
summary: 餐厅需要确认顾客和工作人员可以查看哪些订餐记录。
level: hard
lab: yummy
---

Yummy 为顾客提供预订和日历提醒，员工使用工作台管理订餐记录。请核对两类人员的数据访问范围，分别提交 Web 和数据库的 Flag。

**访问说明** 将 yummy.trytopwn.test 映射到目标 IP，通过 HTTP 访问。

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
