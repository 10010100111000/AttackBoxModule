---
category: Linux Privilege Escalation
tags:
  - Path Traversal
  - SSH
summary: 从 rosa 用户出发，检查本机服务、SSH 转发与内部监控站点。
level: easy
lab: chemistry
---

你已经取得 Chemistry 主机上的普通用户访问权限。主机还运行着一个用于查看系统状态的内部监控站点。请检查本机监听服务与访问边界，理解 SSH 本地端口转发的作用，并完成后续 Linux 权限提升。

**目标：** 取得该主机的 Root 阶段 Flag。

~~~quiz
title: Monitoring Dashboard Root
kind: flag
prompt: |
  完成内部监控服务的安全评估并取得 Root 阶段 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
~~~
