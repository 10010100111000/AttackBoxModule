---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 检查 Conversor 的系统维护授权是否与值班人员的职责相符。
level: easy
lab: conversor
---

Conversor 的值班人员负责日常系统维护。请核对维护程序授予的实际权限，提交系统管理员的 Root Flag。

~~~quiz
title: 报告服务器的系统管理员
kind: flag
prompt: |
  请提交负责维护 Conversor 主机的系统管理员持有的完整 Root Flag。
answer: "TTP{46896c3fa0e8f3bb}"
match: trim
hint: 查看系统维护功能使用了哪些权限，以及它处理的数据来自哪里。
~~~
