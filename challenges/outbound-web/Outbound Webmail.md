---
category: Web Security
tags:
  - Insecure Deserialization
summary: Outbound 的邮件系统运行着 Webmail 服务。检查账户设置流程与服务端对用户数据的处理方式。
level: easy
lab: outbound
---

# Outbound Webmail

Outbound 为员工提供内部 Webmail 服务。检查应用版本、账户设置流程与服务端对用户数据的处理方式，评估该服务的安全边界。

**访问入口：** `http://mail.outbound.test/`

将靶机 IP 映射到 `mail.outbound.test` 后访问。

**初始凭据：** `tyler` / `LhKL1o9Nm3X2`。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  提交邮件服务 Web 执行阶段对应的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
hint: |
  先确认 Webmail 的真实产品与版本，再观察账户设置中的图片上传请求。留意请求参数与上传文件名如何被服务端保存和处理。
~~~
