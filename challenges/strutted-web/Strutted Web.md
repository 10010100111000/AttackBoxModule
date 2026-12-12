---
category: Web Security
tags:
  - File Upload
  - Path Traversal
  - Credential Reuse
  - SSH
summary: 图片分享服务与员工的主机账户是否相互独立？
level: medium
lab: strutted
---

Strutted 供设计团队交换产品预览图。请核对图片服务和员工个人资料的访问范围，分别提交应用服务账户和普通主机用户的 Flag。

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
