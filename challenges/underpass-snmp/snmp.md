---
category: Linux Fundamentals
tags:
  - SNMP
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 从网络服务信息收集中寻找业务系统和 Linux 账户之间的关联。
level: easy
lab: underpass
---

# Underpass — 服务枚举

目标主机除了常见的 TCP 服务，还提供了可供枚举的网络管理信息。检查这些信息与业务系统、账户记录之间的关联，取得普通 Linux 用户的访问权限。

~~~quiz
title: User Flag
kind: flag
prompt: |
  识别目标服务及其关联的业务账户信息，取得 Linux 普通用户权限，读取其主目录中的 `user.txt` 并提交 Flag。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: 完整枚举 UDP 服务提供的系统描述信息，结合实际 Web 入口进行判断。
~~~
