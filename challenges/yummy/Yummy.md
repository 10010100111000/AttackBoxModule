---
category: Linux Privilege Escalation
tags:
  - Path Traversal
  - JWT
  - SQLi
  - Cron
  - SSH
  - Credential Reuse
  - Sudo
summary: Yummy 是一台以餐厅预订网站为入口的 Linux 主机。请完成从初始访问到系统提权的完整安全评估。
level: hard
lab: yummy
---

Yummy 提供在线餐厅预订服务。请从靶机初始状态开始开展黑盒安全评估，枚举对外服务，调查网站及其关联的主机服务，取得普通用户访问权限，并进一步完成本地权限提升。

将靶机 IP 映射到 `yummy.trytopwn.test`，从网站开始调查。

~~~quiz
title: User Flag
kind: flag
prompt: |
  取得目标主机上的普通 Linux 用户权限后，提交该用户主目录中 user.txt 文件保存的完整 Flag。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  完成 Linux 本地权限提升并取得 root 权限后，提交 root.txt 文件中保存的完整 Flag。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
~~~
