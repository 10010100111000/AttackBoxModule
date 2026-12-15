---
category: Linux Fundamentals
tags:
  - Credential Reuse
  - SSH
summary: "服务身份资料的暴露是否会影响普通系统账户的访问边界？"
level: easy
lab: soulmate
---
Soulmate 的社区应用与 Erlang 服务使用不同的身份运行。请从公开文件门户开始，调查文件服务和社区应用暴露的服务资料，验证其中的账户信息是否能够用于主机上的 OpenSSH 登录，并确认登录后的实际用户身份。

本题只提交主机普通用户的 Flag。无需先完成其他 Soulmate Challenge。

**访问入口：**
- 社区主站：`http://soulmate.trytopwn.test/`
- 文件门户：`http://ftp.soulmate.trytopwn.test/`

请将以上两个主机名解析到当前靶机 IP。每道专项 Challenge 都从靶机初始状态开始，不依赖其他 Challenge 的完成结果。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{bajia2thwfgp473x}"
match: trim
hint: 比较业务身份与主机账户的访问条件。
~~~
