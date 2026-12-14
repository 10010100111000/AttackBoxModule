---
category: Linux Privilege Escalation
tags:
  - SSH
summary: "系统服务之间是否保持独立的权限边界？"
level: medium
lab: soulmate
---

Soulmate 为用户提供社区交友服务，主机还运行着文件协作、OpenSSH 和 Erlang/OTP 服务。请从靶机初始状态开始，自行侦察公开服务并识别社区应用与文件协作入口，沿着真实账户资料取得普通 Linux 用户访问权限，再检查内部 Erlang 服务及其访问条件，验证普通用户与系统管理员之间的权限边界。题面不预先提供域名、端口清单、SSH 服务信息、内部服务端口或已有 Shell。

**访问入口：** http://<靶机IP>:80/。如果业务响应或页面链接揭示其他主机名，再自行配置本地解析。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{5nvwfhwqc2yebnnu}"
match: trim
hint: 区分不同服务的运行身份与授权方式。
~~~
