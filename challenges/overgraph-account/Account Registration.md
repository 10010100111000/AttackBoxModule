---
category: Web Security
tags:
  - NoSQLi
  - OTP Bypass
  - GraphQL
  - GraphQL
summary: 新员工需要完成账户注册，并访问只对本人开放的入职消息。
level: hard
lab: overgraph
---

# Account Registration

OverGraph 为员工提供统一的图数据管理门户。请从公开公司网站开始，检查账户注册流程，并访问新账户收到的私有业务消息。

**访问入口：** http://graph.trytopwn.test/

请将以下三个主机名都映射到靶机 IP：`graph.trytopwn.test`、`internal.graph.trytopwn.test`、`internal-api.graph.trytopwn.test`。从公开首页开始，通过页面提供的入口进入员工门户。

本题只考察账户注册与私有 Inbox 阶段，不要求访问管理控制台、媒体处理服务或 SSH。

~~~quiz
title: Onboarding Reference
kind: flag
prompt: |
  完成新员工账户注册，并从该账户的私有 Inbox 中提交完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
hint: |
  先正常申请邮箱验证码，观察错误验证码与有效验证码的响应。再检查验证接口如何处理 JSON 中的 code 字段类型，以及服务端是否始终要求它是字符串。
~~~
