---
category: Linux Fundamentals
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 目标主机提供远程接入服务，认证交换中的信息可能暴露可用于登录的凭据。
level: easy
lab: expressway
---

目标环境是一台 Linux 主机。请调查主机提供的远程接入服务，确认身份验证流程中是否暴露可用于登录的材料，并取得普通系统用户的访问标记。

~~~quiz
title: 普通系统用户的访问标记
kind: flag
prompt: |
  提交通过远程访问取得的普通系统用户所持有的完整 User Flag。
answer: "TTP{h26ibitfcz26y2np}"
hint: 观察公开服务在身份验证阶段交换的信息，区分一般协商参数与可用于身份验证的材料；确认凭据有效后，再验证普通账户访问。
match: trim
~~~
