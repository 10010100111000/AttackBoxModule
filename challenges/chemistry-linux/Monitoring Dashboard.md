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
title: 晶体分析服务器的用户账户
kind: flag
prompt: |
  请提交 CIF Analyzer 所在主机上普通用户持有的完整 User Flag。
answer: "TTP{zjwn4c7n6jic7uk2}"
match: trim
~~~

~~~quiz
title: 实验室服务器的系统管理员
kind: flag
prompt: |
  请提交 Chemistry 主机系统管理员保管的完整 Root Flag。
answer: "TTP{4wits3fcdmie46uh}"
match: trim
~~~
