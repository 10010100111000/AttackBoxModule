---
category: Web Security
tags:
  - Insecure Deserialization
summary: 一封看似普通的内部邮件，可能保留着系统迁移前后的业务记录。
level: easy
lab: outbound
---

Outbound 的邮件服务保存着员工往来记录。请核对员工资料的访问范围，分别提交邮件审计和 Jacob 邮箱迁移记录的 Flag。

**访问入口：** `http://mail.outbound.test/`

请将靶机 IP 映射到 `mail.outbound.test`。

~~~quiz
title: 邮件服务的内部审计记录
kind: flag
prompt: |
  请提交 Outbound 邮件服务内部审计记录中的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: Jacob 的邮箱迁移记录
kind: flag
prompt: |
  请提交 Jacob 邮箱迁移记录中的完整 Flag。邮件服务的内部审计记录有单独的提交项。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~
