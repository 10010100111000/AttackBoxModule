---
category: Web Security
tags:
  - JWT
summary: The quarterly access review is ready, but the security team cannot find the administrator's final record.
level: medium
lab: principal
---

Principal's IT Security team is preparing its quarterly identity and access review. The employee portal is available again, and the operations team has confirmed that ordinary employee services are working.

The security review is still incomplete. The team needs the final audit record from the internal platform before it can close the review. Start from the public portal; no existing session or previous Challenge completion is provided.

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
