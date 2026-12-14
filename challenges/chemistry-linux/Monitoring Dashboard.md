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

Chemistry 主机的 CIF Analyzer 和系统监控服务承担不同工作。请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。先从 CIF Analyzer 的公开入口开始，独立完成文件解析漏洞利用、凭据恢复和 rosa SSH 登录，再检查内部监控服务与系统维护权限，完成 Root 阶段验证。

本挑战包含两个递进阶段：先取得 rosa 用户权限，再取得 Root 权限。两个阶段都在本题启动的同一台靶机中完成。

**访问入口：** http://靶机IP:5000/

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
