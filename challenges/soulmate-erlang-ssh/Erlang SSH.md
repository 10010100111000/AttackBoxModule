---
category: Linux Privilege Escalation
tags:
  - SSH
summary: "普通用户的主机访问已经建立，系统服务之间是否仍保持独立的权限边界？"
level: medium
lab: soulmate
---
Soulmate 主机同时运行 OpenSSH 与 Erlang SSH 服务。请从公开文件门户开始，独立调查文件服务、社区应用和主机账户之间的权限边界，再检查 Erlang SSH 服务的版本与认证前处理行为，验证普通用户与系统管理员之间的权限边界。

本题只提交系统管理员阶段的 Flag。无需先完成 SSH Foothold 或其他 Soulmate Challenge。

**访问入口：**
- 社区主站：`http://soulmate.trytopwn.test/`
- 文件门户：`http://ftp.soulmate.trytopwn.test/`

请将以上两个主机名解析到当前靶机 IP。每道专项 Challenge 都从靶机初始状态开始，不依赖其他 Challenge 的完成结果。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{5nvwfhwqc2yebnnu}"
match: trim
hint: 区分不同服务的运行身份与授权方式。
~~~
