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
title: 博客服务器的系统管理员
kind: flag
prompt: |
  请提交 Dog Blog 主机系统管理员持有的完整 Root Flag。
answer: "TTP{sfb7bixnizrr7xl2}"
match: trim
hint: 调查用户被允许以更高权限启动的已有程序。
~~~
