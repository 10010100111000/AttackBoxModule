---
category: Web Security
tags:
  - Insecure Deserialization
summary: Outbound 的邮件系统看起来运行正常，但它的管理功能并不一定只处理图片。
level: easy
lab: outbound
---

Outbound 为员工提供了一个内部 Webmail 服务。请从公开入口开始检查应用，确认服务端在处理用户设置时是否正确隔离了上传内容与会话数据。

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
