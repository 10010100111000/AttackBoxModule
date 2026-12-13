---
category: Linux Privilege Escalation
tags:
  - SSH
  - Sudo
summary: 评分服务与系统维护由不同账户负责，实际权限是否符合分工？
level: easy
lab: perfection
---

Perfection 的评分服务由工作人员日常维护。请评估普通用户和系统管理员能访问的资料，分别提交 User Flag 和 Root Flag。

~~~quiz
title: 评分服务器的普通用户
kind: flag
prompt: |
  请提交 Perfection 主机上普通用户持有的完整 User Flag。
answer: "TTP{p4n6d2f7k3m5qvta}"
match: trim
~~~

~~~quiz
title: 评分服务器的系统管理员
kind: flag
prompt: |
  请提交 Perfection 主机系统管理员持有的完整 Root Flag。
answer: "TTP{c5r7h2m4w6k3nqpa}"
match: trim
~~~
