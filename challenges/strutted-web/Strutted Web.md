---
category: Web Security
tags:
  - File Upload
  - Path Traversal
  - Credential Reuse
  - SSH
summary: Strutted makes image sharing look effortless. Assess the service and determine what access its application can expose.
level: medium
lab: strutted
---

Strutted is a small image-hosting service used by a design team to exchange product previews. You have been asked to assess the public service and determine whether its application access is properly separated from the host account.

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 取得 Strutted Web 服务账户的 Flag
kind: flag
prompt: |
  在应用服务账户权限范围内取得并提交完整 Flag。
answer: "TTP{h4n7k2m5q6r3s4vw}"
match: trim
~~~

