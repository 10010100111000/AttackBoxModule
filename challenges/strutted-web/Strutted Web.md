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

**Access:** http://strutted.trytopwn.test/

Map this hostname to the target IP in your AttackBox hosts file. The lab uses a private training domain and does not provide public DNS.

~~~quiz
title: 取得 Strutted Web 服务账户的 Flag
kind: flag
prompt: |
  在应用服务账户权限范围内取得并提交完整 Flag。
answer: "TTP{h4n7k2m5q6r3s4vw}"
match: trim
~~~

~~~quiz
title: 取得 Strutted 主机普通用户的 Flag
kind: flag
prompt: |
  提交你从该主机普通用户权限范围内取得的完整 Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
~~~
