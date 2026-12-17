---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 一台 Linux 主机的访问控制策略需要接受一次独立的安全评估。
level: easy
lab: expressway
---

请从平台提供的目标开始，对主机进行完整安全评估，自行发现可访问的攻击面并完成利用，最终取得目标系统 root 权限。

~~~quiz
title: 获取普通用户账户的 Flag
kind: flag
prompt: |
  提交通过远程访问取得的普通 Linux 用户所持有的完整 User Flag。
answer: "TTP{h26ibitfcz26y2np}"
hint: 从目标提供的网络服务开始调查，确认可用于远程访问的凭据，并验证登录后的 Linux 身份。
match: trim
~~~

~~~quiz
title: 获取 root 用户的 Flag
kind: flag
prompt: |
  取得目标系统 root 权限后，提交完整 Root Flag。
answer: "TTP{bduc3ysepy6mnxdw}"
hint: 取得普通账户会话后，检查其可执行的高权限操作，并观察相关程序在不同执行上下文中的行为差异。
match: trim
~~~
