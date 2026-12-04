---
category: Web Security
tags:
  - Insecure Deserialization
summary: 一封看似普通的内部邮件，可能保留着系统迁移前后的访问线索。
level: easy
lab: outbound
---

Outbound 的邮件服务保存了员工的往来记录。你已经拿到初始 Webmail 账号，现在需要继续调查邮件服务的会话与账户关系，确认 Jacob 的邮箱是否包含尚未归档的迁移记录。

**访问入口：** `http://mail.outbound.test/`

请将靶机 IP 映射到 `mail.outbound.test`。初始 Webmail 账号为 `tyler`，密码为 `LhKL1o9Nm3X2`。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  提交 邮件服务中保存的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: 获取 Jacob 邮箱迁移记录中的 Flag
kind: flag
prompt: |
  提交 Jacob 邮箱中迁移审计邮件正文保存的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~
