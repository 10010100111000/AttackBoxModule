---
category: Web Security
tags:
  - NoSQLi
summary: 新员工需要完成账户注册，并访问只对本人开放的入职消息。
level: hard
lab: overgraph
---

# 账户注册

OverGraph 为员工提供统一的图数据管理门户。请检查员工门户的账户注册流程，并访问新账户收到的私有业务消息。

**初始访问入口：** `http://internal.graph.ttp/register`。请将 `internal.graph.ttp` 映射到靶机 IP。门户的注册页面和 API 使用同一主机，无需额外发现 API 虚拟主机。

~~~quiz
title: 新员工私有入职消息
kind: flag
prompt: |
  完成新员工账户注册，并从该账户的私有 Inbox 中提交完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
hint: |
  先正常申请邮箱验证码，提交普通错误值并观察响应。再使用浏览器开发者工具或代理检查验证请求中的 JSON，留意服务端如何处理 code 字段的数据类型。
~~~
