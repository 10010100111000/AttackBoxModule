---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 对一处公开的 MariaDB 服务进行认证审计和数据库对象枚举，确认可读取的数据范围。
tags:
  - MySQL
  - MariaDB
  - Database Enumeration
  - Credential Auditing
---
# 数据库服务审计

Northstar 的旧应用仍然使用独立的 MariaDB 实例保存部分运行记录。数据库服务对网络开放，但账户权限和凭据策略尚未完成复核。

请识别数据库服务，使用有限的常见凭据候选进行认证审计，并检查登录账户能够访问的数据库、表和字段。

~~~quiz
title: MariaDB 数据标记
kind: flag
prompt: 提交你从 MariaDB 业务记录中查询到的完整标记值。
answer: "TTP{footprinting_mysql_1e72d4}"
hint: 先确认数据库类型和版本，再枚举可访问的数据库对象与记录。
match: trim
~~~
