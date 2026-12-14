---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Path Traversal
  - SSH
summary: 从公开 CIF 分析应用开始，检查普通账户、本机服务与系统维护权限之间的边界。
level: easy
lab: chemistry
---

Chemistry 主机的 CIF Analyzer 和系统监控服务承担不同工作。请从分配的靶机初始状态开始，自行侦察对外服务并识别 CIF Analyzer 的实际入口，通过真实文件上传与结构解析路径取得 rosa 用户权限，再检查本机服务、SSH 转发与内部监控站点，完成系统管理员阶段的验证。题面不预先提供域名、端口清单、SSH 服务信息或已有 Shell。

本挑战包含两个递进阶段：先取得 rosa 用户权限，再取得 Root 权限。两个阶段使用同一台靶机；无需先完成 CIF Analyzer Web Challenge。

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
  从靶机初始状态独立完成 CIF Analyzer 到 rosa 用户的访问路径，再审查内部监控服务并取得 Root 阶段 Flag。
answer: "TTP{4wits3fcdmie46uh}"
match: trim
~~~
