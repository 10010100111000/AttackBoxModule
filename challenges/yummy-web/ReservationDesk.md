---
category: Web Security
tags:
  - Path Traversal
  - JWT
  - SQLi
summary: 一笔订座从顾客提交到餐厅确认，会经过网站和数据库两个服务。
level: hard
lab: yummy
---

顾客在 Yummy 预订餐位，餐厅员工在工作台核对订单。网站负责处理预订请求，数据库负责保存记录。

请分别提交网站运行账户和数据库服务账户保管的 Flag。

~~~quiz
title: 预订网站的运行账户
kind: flag
prompt: |
  请提交负责运行 Yummy 预订网站的服务账户所持有的完整 Web Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  顾客和餐厅员工都能登录网站，这两类业务账户都不属于网站运行账户。
~~~

~~~quiz
title: MySQL 服务账户
kind: flag
prompt: |
  请提交由 Yummy 的 MySQL 服务账户保管的完整 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
hint: |
  这枚 Flag 属于运行数据库的系统账户。订单号、顾客编号等业务数据不符合要求。
~~~
