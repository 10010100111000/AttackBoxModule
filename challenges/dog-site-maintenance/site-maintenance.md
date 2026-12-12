---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: Dog Blog 的日常维护授权是否超出了普通用户的职责？
level: easy
lab: dog
---

Dog Blog 允许值班人员参与站点维护。请评估维护工具授予的权限，提交系统管理员的 Root Flag。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{sfb7bixnizrr7xl2}"
match: trim
hint: 调查用户被允许以更高权限启动的已有程序。
~~~
