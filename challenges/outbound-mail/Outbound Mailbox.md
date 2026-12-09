---
category: Web Security
tags:
  - Insecure Deserialization
summary: 一封看似普通的内部邮件，可能保留着系统迁移前后的业务记录。
level: easy
lab: outbound
---

Outbound 的邮件服务保存着员工往来记录。请在完成前置应用评估后，继续检查邮件系统的正常业务与账户访问边界，并提交本阶段的验证结果。

**访问入口：** `http://mail.outbound.test/`

请将靶机 IP 映射到 `mail.outbound.test`。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  提交邮件服务阶段对应的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: 获取 Jacob 邮箱迁移记录中的 Flag
kind: flag
prompt: |
  提交员工邮箱记录阶段对应的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~
