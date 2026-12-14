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

Perfection Learning Services 提供成绩计算服务，并由 Linux 主机承载应用与日常维护任务。请从分配的靶机初始状态开始，自行侦察对外服务与公开应用入口，通过真实应用路径取得普通用户访问权限，再检查本地账户资料、凭据管理方式与系统权限配置，完成主机安全评估。题面不预先提供域名、端口清单、SSH 服务信息或已有用户立足点。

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
