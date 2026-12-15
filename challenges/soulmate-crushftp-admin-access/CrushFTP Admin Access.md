---
category: Web Security
tags:
  - Authentication Bypass
summary: "文件门户用于团队协作，其管理功能是否仅对授权人员开放？"
level: medium
lab: soulmate
---
Soulmate 除了社区主站，还提供独立的文件协作门户。请从文件门户的公开入口开始，检查管理功能的认证与授权边界，验证是否能够访问文件服务管理区。

本题只提交文件服务管理区的 Flag。无需先完成其他 Soulmate Challenge。

**访问入口：**
- 社区主站：`http://soulmate.trytopwn.test/`
- 文件门户：`http://ftp.soulmate.trytopwn.test/`

请将以上两个主机名解析到当前靶机 IP。每道专项 Challenge 都从靶机初始状态开始，不依赖其他 Challenge 的完成结果。

~~~quiz
title: 获取文件服务管理区的 Flag
kind: flag
prompt: |
  提交文件服务管理区对应的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: 比较普通访问与管理功能的授权条件。
~~~
