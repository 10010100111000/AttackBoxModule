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
title: 取得 Strutted 主机普通用户的 Flag
kind: flag
prompt: |
  提交你从该主机普通用户权限范围内取得的完整 Flag。
answer: "TTP{m2q7r5c4d6p3t9ab}"
match: trim
~~~
