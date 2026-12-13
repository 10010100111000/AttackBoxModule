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
title: 图片服务器的普通用户
kind: flag
prompt: |
  请提交 Strutted 主机上普通用户持有的完整 User Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
~~~

~~~quiz
title: 图片服务器的系统管理员
kind: flag
prompt: |
  请提交 Strutted 主机系统管理员持有的完整 Root Flag。
answer: "TTP{n4v6s2h5k7c3p6rd}"
match: trim
~~~
