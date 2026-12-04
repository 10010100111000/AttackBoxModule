---
category: Linux Fundamentals
tags:
  - Insecure Deserialization
  - SSH
summary: 邮件系统中的身份信息与主机账户并非总是使用同一套凭据。
level: easy
lab: outbound
---

Outbound 的邮件服务与 Linux 主机由不同的认证流程管理。完成前置 Webmail 与邮箱调查后，继续确认邮件中留下的主机访问信息，并验证该身份在系统中的实际权限。

**访问入口：** `http://mail.outbound.test/`  
**SSH：** `mail.outbound.test:22`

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

~~~quiz
title: 获取 Jacob Linux 用户的 Flag
kind: flag
prompt: |
  提交 Jacob Linux 用户权限范围内的完整 Flag。
answer: "TTP{ie36nxbueaxhz7he}"
match: trim
~~~
