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

Chemistry 主机的 CIF Analyzer 和系统监控服务承担不同工作。请从分配的靶机初始状态开始，自行侦察并发现 CIF Analyzer 的实际入口，再核对普通用户与系统维护服务之间的访问边界，完成系统管理员阶段的验证。题面不预先提供域名、端口清单或服务入口。

本挑战包含两个递进阶段：先取得 rosa 用户权限，再取得 Root 权限。两个阶段使用同一台靶机。

~~~quiz
title: 取得 rosa 用户访问
kind: flag
prompt: |
  完成 CIF Analyzer 的初始访问，取得 rosa 用户权限并提交该阶段 Flag。
answer: "TTP{zjwn4c7n6jic7uk2}"
match: trim
~~~

~~~quiz
title: Monitoring Dashboard Root
kind: flag
prompt: |
  从 rosa 用户立足点出发，完成内部监控服务的安全评估并取得 Root 阶段 Flag。
answer: "TTP{4wits3fcdmie46uh}"
match: trim
~~~
