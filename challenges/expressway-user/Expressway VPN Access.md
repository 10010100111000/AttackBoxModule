---
category: Linux Fundamentals
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 目标主机提供了若干可供外部检查的服务。请从平台给出的目标开始，找到建立普通用户会话所需的信息。
level: easy
lab: expressway
---

目标环境是一台 Linux 主机。请从目标提供的公开服务开始调查，确认可用的身份验证方式，取得普通账户会话，并提交该账户持有的 Flag。

**目标：** 使用平台分配的靶机 IP。从可达网络服务开始自行调查，无需预先配置域名映射。

~~~quiz
title: 获取普通用户账户的 Flag
kind: flag
prompt: |
  提交通过远程访问取得的普通 Linux 用户所持有的完整 Flag。
answer: "TTP{h26ibitfcz26y2np}"
hint: 观察公开服务在身份验证阶段交换的信息，区分一般协商参数与可用于身份验证的材料；确认凭据有效后，再验证普通账户访问。
match: trim
~~~
