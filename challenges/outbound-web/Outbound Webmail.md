---
category: Web Security
tags:
  - Insecure Deserialization
summary: Outbound 的邮件系统看起来运行正常，但它的账户设置与会话管理仍需要接受安全审查。
level: easy
lab: outbound
---

Outbound 为员工提供内部 Webmail 服务。请从公开入口开始检查应用，了解正常的账户设置、邮件与会话流程，并评估服务端如何处理用户提交的数据。

**访问入口：** `http://<靶机IP>:80/`。检查 HTTP 响应；如果服务重定向到主机名，请从响应中识别该名称，再自行配置本地解析。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  提交邮件服务阶段对应的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~
