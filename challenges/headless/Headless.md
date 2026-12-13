---
category: Linux Privilege Escalation
tags:
  - XSS
  - Command Injection
  - Sudo
summary: 支持门户和内部运维功能处理着不同来源的信息，请检查其跨身份业务边界。
level: medium
lab: htb-headless
---

Headless 的公开网站仍在建设中，支持团队已开放联系表单。请从公开业务开始，核对客服和运维人员处理资料时的权限边界。

本题包含主机普通用户和系统管理员两个目标，可复用同一靶机的专项练习成果。

~~~quiz
title: 支持门户的主机用户
kind: flag
prompt: |
  请提交 Headless 服务器上普通系统用户持有的完整 User Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 观察支持请求如何被处理，以及哪些身份会接触相关资料。
~~~

~~~quiz
title: 支持门户的系统管理员
kind: flag
prompt: |
  请提交 Headless 服务器的系统管理员持有的完整 Root Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 比较系统维护工作的授权范围与实际运行环境。
~~~
