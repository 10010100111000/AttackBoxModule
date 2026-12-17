---
category: Web Security
tags:
  - NoSQLi
  - OTP Bypass
  - GraphQL
summary: 新员工需要完成账户注册，并访问只对本人开放的入职消息。
level: hard
lab: overgraph
---

# Account Registration

OverGraph 为员工提供统一的图数据管理门户。请从公开公司网站开始，检查账户注册流程，并访问新账户收到的私有业务消息。

**初始访问入口：** `http://graph.trytopwn.test/`。该公开站点按 Host 选择应用，因此先将 `graph.trytopwn.test` 映射到靶机 IP。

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
