---
category: Linux Privilege Escalation
tags:
  - Sudo
  - SSH
summary: Strutted 的日常维护授权是否符合员工职责？
level: medium
lab: strutted
---

设计团队使用 Strutted 分享产品预览，维护人员负责服务器的日常管理。请核对系统授权，分别提交普通用户和系统管理员的 Flag。

~~~quiz
title: 取得 Strutted 普通用户的 Flag
kind: flag
prompt: |
  提交 Strutted 普通系统用户的完整 Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
~~~

~~~quiz
title: 取得 Strutted Root Flag
kind: flag
prompt: |
  取得该主机的 root 权限，并提交 root 权限范围内的完整 Flag。
answer: "TTP{n4v6s2h5k7c3p6rd}"
match: trim
~~~
