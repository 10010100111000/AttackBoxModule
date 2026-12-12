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
title: 取得普通 Linux 用户的 Flag
kind: flag
prompt: |
  取得普通用户的主机访问权限后，提交该用户的完整 Flag。
answer: "TTP{p4n6d2f7k3m5qvta}"
match: trim
~~~

~~~quiz
title: 取得系统管理员的 Flag
kind: flag
prompt: |
  完成主机权限提升并取得系统管理员权限，提交 Root Flag。
answer: "TTP{c5r7h2m4w6k3nqpa}"
match: trim
~~~
