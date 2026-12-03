---
category: Linux Privilege Escalation
tags:
  - SSH
  - Sudo
summary: 一份本地账户迁移记录，可能隐藏着继续深入主机所需的线索。
level: easy
lab: perfection
---

# From Susan to Root

你已经取得 Perfection 主机上的普通用户立足点。请继续检查本地账户资料、凭据管理方式与系统权限配置，完成主机安全评估。

提交 User 与 Root 两个阶段的 Flag。两个阶段共用同一台靶机，不需要重新启动另一套环境。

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
