---
category: Web Security
tags:
  - NoSQLi
summary: 新员工需要完成账户注册，并访问只对本人开放的入职消息。
level: hard
lab: overgraph
---

# 账户注册

OverGraph 为员工提供统一的图数据管理门户。请从公开公司网站开始，检查账户注册流程，并访问新账户收到的私有业务消息。

**初始访问入口：** `http://graph.trytopwn.test/`。请将该域名映射到靶机 IP。公开站点会将访问引向该域名；随后通过虚拟主机枚举发现管理门户。注册时，继续检查浏览器实际发出的验证请求，从请求中识别 API 所使用的主机名。

~~~quiz
title: 新员工私有入职消息
kind: flag
prompt: |
  完成新员工账户注册，并从该账户的私有 Inbox 中提交完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
hint: |
  先从公开站点的跳转确认基础域名，再通过 Host 枚举寻找管理门户。进入注册页面并申请验证码时，使用浏览器开发者工具或代理检查实际请求，确认验证接口使用的主机名；随后比较普通错误验证码与 JSON 中不同类型 code 值的响应。
~~~
