---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 对一处公开的 PostgreSQL 服务进行凭据审计和数据库对象枚举，确认登录账户能够读取的数据。
tags:
  - PostgreSQL
  - Database Enumeration
  - Credential Auditing
---
# PostgreSQL 数据库审计

Northstar 的一项旧服务仍使用 PostgreSQL 保存审计记录。该数据库实例对网络开放，账户口令和远程访问策略需要重新核查。

请识别 PostgreSQL 服务，使用有限的常见凭据候选完成认证审计，并检查当前账户可访问的数据库对象。

~~~quiz
title: PostgreSQL 数据标记
kind: flag
prompt: 提交你从 PostgreSQL 审计记录中查询到的完整标记值。
answer: "TTP{footprinting_postgres_7a2f1c}"
hint: 确认数据库类型后，检查认证方式、数据库名称、Schema 和可查询的表。
match: trim
~~~
