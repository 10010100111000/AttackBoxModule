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
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{xjnnz7atrypene5w}"
match: trim
hint: 比较网络管理功能收到的业务信息与实际执行结果。
~~~
