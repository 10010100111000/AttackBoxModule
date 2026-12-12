---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Path Traversal
  - SSH
summary: 研究团队希望确认晶体分析服务与主机监控系统能否各自独立运行。
level: easy
lab: chemistry
---

实验室用 CIF Analyzer 处理晶体结构资料，由运维团队监控服务器状态。请审查两项工作涉及的账户权限，分别提交普通用户和系统管理员的 Flag。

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
