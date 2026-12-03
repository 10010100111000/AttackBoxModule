---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Path Traversal
  - SSH
summary: 从 CIF Analyzer 的普通用户立足点开始，检查本机服务、SSH 转发与内部监控站点。
level: easy
lab: chemistry
---

Chemistry 主机的 CIF Analyzer 和系统监控服务分别承担不同的工作。请先通过公开应用取得普通用户访问权限，再检查本机监听服务与访问边界，理解 SSH 本地端口转发的作用，并完成 Linux 权限提升。

本挑战包含两个递进阶段：先取得 rosa 用户权限，再取得 Root 权限。两个阶段使用同一台靶机。

**访问入口：** http://靶机IP:5000/

~~~quiz
title: 取得 rosa 用户访问
kind: flag
prompt: |
  完成 CIF Analyzer 的初始访问，取得 rosa 用户权限并提交该阶段 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
~~~

~~~quiz
title: Monitoring Dashboard Root
kind: flag
prompt: |
  从 rosa 用户立足点出发，完成内部监控服务的安全评估并取得 Root 阶段 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
~~~
