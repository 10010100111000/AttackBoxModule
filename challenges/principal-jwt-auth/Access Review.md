---
category: Web Security
tags:
  - JWT
  - JWE
  - Authentication Bypass
summary: The quarterly access review is ready, but the security team cannot find the administrator's final record.
level: medium
lab: principal
---

Principal's IT Security team is preparing its quarterly identity and access review. The employee portal is available again, and the operations team has confirmed that ordinary employee services are working.

The security review is still incomplete. The team needs the final audit record from the internal platform before it can close the review.

**Portal:** http://<靶机IP>:8080/

~~~quiz
title: 获取身份安全审计记录中的 Flag
kind: flag
prompt: |
  利用身份认证流程中的漏洞访问管理员审计记录，提交其中的完整 Web Flag。
answer: "TTP{principal_jwe_plainjwt_admin_2026}"
match: trim
~~~
