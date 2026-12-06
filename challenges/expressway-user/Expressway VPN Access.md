---
category: Linux Fundamentals
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 远程接入配置留下了可被离线验证的痕迹，真正的入口藏在网络服务协商中。
level: easy
lab: expressway
---

目标环境是一台提供远程接入服务的 Linux 主机。运维人员只留下了少量网络配置记录；请从公开服务开始调查，找到能够建立普通用户会话的有效凭据，并读取该账户持有的 Flag。

**访问入口：** `<TARGET_IP>`

如攻击机无法解析目标名称，请将目标 IP 映射到 `expressway.trytopwn.test`。

~~~quiz
title: 获取普通用户账户的 Flag
kind: flag
prompt: |
  提交通过远程访问取得的普通 Linux 用户所持有的完整 Flag。
answer: "TTP{h26ibitfcz26y2np}"
match: trim
~~~
