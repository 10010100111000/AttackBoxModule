---
category: Web Security
tags:
  - JWT
summary: 内部平台的季度身份审查尚未完成，安全团队需要取得管理员审计记录。
level: medium
lab: principal
---

Principal 的 IT 安全团队正在进行季度身份与访问审查。请从公开员工门户开始，检查身份认证与管理员访问边界，取得内部平台中的最终审计记录。本题从全新靶机开始，不提供已有会话，也不依赖其他 Challenge 的完成记录。

**Portal:** http://<靶机IP>:8080/

~~~quiz
title: 获取身份安全审计记录中的 Flag
kind: flag
prompt: |
  完成对受保护审计记录的访问验证，提交其中的完整 Web Flag。
answer: "TTP{principal_jwe_plainjwt_admin_2026}"
match: trim
hint: |
  先检查 HTTP 响应头和前端脚本，确认认证框架及其公开密钥端点。注意 JWE 加密解决的是机密性，不能单独证明内部身份声明经过可信签名验证。
~~~
