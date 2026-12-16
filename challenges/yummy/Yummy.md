---
category: Linux Privilege Escalation
tags:
  - Path Traversal
  - JWT
  - SQLi
  - MySQL FILE
  - Cron
  - Mercurial
  - SSH
  - Credential Reuse
  - Sudo
  - Linux Privilege Escalation
summary: Yummy 是一台以餐厅预订网站为入口的 Linux 主机。请完成从初始访问到系统提权的完整安全评估。
level: hard
lab: yummy
---

Yummy 提供在线餐厅预订服务。请从靶机初始状态开始开展黑盒安全评估，枚举对外服务，调查网站及其关联的主机服务，取得普通用户访问权限，并进一步完成本地权限提升。

**初始访问入口：** `http://<靶机 IP>:80/`（HTTP TCP/80）。后续 SSH 服务使用 TCP/22。通过平台分配的靶机 IP 直接访问，无需配置额外域名。

~~~quiz
title: User Flag
kind: flag
prompt: |
  取得目标主机上的普通 Linux 用户权限后，提交该用户主目录中 user.txt 文件保存的完整 Flag。
hint: 检查日历提醒与文件下载之间的请求关系，取得 Web 管理权限后，再观察计划任务生成的备份内容及其版本历史。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  完成 Linux 本地权限提升并取得 root 权限后，提交 root.txt 文件中保存的完整 Flag。
hint: 进入 QA 账户后检查允许执行的 Mercurial 命令及其目标仓库；进入 dev 后，再核对 sudo rsync 的源路径、目标路径和文件属性保留行为。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
~~~
