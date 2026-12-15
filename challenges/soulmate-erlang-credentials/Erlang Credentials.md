---
category: Linux Fundamentals
tags:
  - Credential Discovery
summary: "应用侧访问建立后，主机上的服务身份资料是否仍受到妥善保护？"
level: medium
lab: soulmate
---
Soulmate 的社区应用由独立服务身份运行，主机上还部署了 Erlang SSH 服务。请从公开文件门户开始，检查文件服务与社区应用的访问边界，再审查 Erlang 服务运行资料的可见范围，确认其中是否包含主机账户认证信息。

本题只提交服务身份资料中的 Flag。无需先完成其他 Soulmate Challenge。

**访问入口：**
- 社区主站：`http://soulmate.trytopwn.test/`
- 文件门户：`http://ftp.soulmate.trytopwn.test/`

请将以上两个主机名解析到当前靶机 IP。每道专项 Challenge 都从靶机初始状态开始，不依赖其他 Challenge 的完成结果。

~~~quiz
title: 获取服务身份资料中的 Flag
kind: flag
prompt: |
  提交服务身份资料中保存的完整 Flag。
answer: "TTP{elxwzxrwwkvpafjq}"
match: trim
hint: 观察服务运行资料由谁维护、哪些账户能够读取。
~~~
