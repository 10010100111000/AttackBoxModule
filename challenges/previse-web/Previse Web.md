---
category: Web Security
tags:
  - Authentication Bypass
  - Command Injection
  - Info Disclosure
summary: "Previse 是一个内部文件托管门户。请从公开入口开始，检查应用的账户边界、文件业务和日志处理流程。"
level: easy
lab: previse
---

# Previse Web

Previse 为内部用户提供文件托管与访问记录服务。维护团队希望确认账户管理、文件存储和日志导出功能是否正确限制了用户权限。

请从公开服务入口开始，完成一次 Web 安全审查。关注浏览器显示结果与服务器原始响应之间的差异，并验证应用服务端实际执行的操作。

**访问入口：** `http://previse.trytopwn.test/`

完成 Web 阶段并取得主机用户访问后，提交 User 阶段的证明。

~~~quiz
title: 获取 Previse 主机用户阶段的 Flag
kind: flag
prompt: |
  提交 Previse 主机 User 阶段对应的完整 Flag。
answer: "TTP{previse_user_8x2q5m7k9v3n}"
match: trim
~~~
