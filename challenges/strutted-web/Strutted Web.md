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
title: 图片分享服务的运行账户
kind: flag
prompt: |
  请提交运行 Strutted 图片分享服务的账户持有的完整 Web Flag。
answer: "TTP{h4n7k2m5q6r3s4vw}"
match: trim
~~~

~~~quiz
title: 图片服务器的普通用户
kind: flag
prompt: |
  请提交 Strutted 主机上普通用户持有的完整 User Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
~~~
