---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 赛事平台在资格确认后提供网络管理功能，请检查这些业务职责之间的权限边界。
level: hard
lab: union
---

UHC 赛事平台除了核对参赛资格，还承担赛事网络管理工作。请评估管理功能的系统权限，提交管理员的 Flag。

~~~quiz
title: 赛事服务器的系统管理员
kind: flag
prompt: |
  请提交 UHC 赛事主机系统管理员持有的完整 Root Flag。
answer: "TTP{xjnnz7atrypene5w}"
match: trim
hint: 比较网络管理功能收到的业务信息与实际执行结果。
~~~
