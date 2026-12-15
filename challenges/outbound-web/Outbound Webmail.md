---
category: Web Security
tags:
  - Roundcube
  - Insecure Deserialization
  - CVE-2025-49113
  - RCE
summary: Outbound 的邮件系统运行着 Webmail 服务。检查账户设置流程与服务端对用户数据的处理方式。
level: easy
lab: outbound
---

# Outbound Webmail

Outbound 为员工提供内部 Webmail 服务。请从公开入口开始，检查应用版本、正常账户设置流程和服务端如何处理用户提交的数据，完成 Web 阶段的安全评估。

**访问入口：** http://mail.outbound.test/

请将靶机 IP 映射到 `mail.outbound.test`，再访问上述地址。本题只考察 Web 服务执行阶段，不要求恢复 Jacob 邮箱密码或进行 SSH 登录。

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
