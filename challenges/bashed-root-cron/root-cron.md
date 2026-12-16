---
category: Linux Privilege Escalation
tags:
  - Web Shell
  - Sudo
  - Cron
summary: 一台开发服务器即将移交运维团队。检查遗留开发功能与主机维护机制之间的权限边界，取得 root 权限。
level: medium
lab: bashed
---

开发团队准备将一台旧服务器移交给运维部门。交接前，负责人希望确认遗留的开发资源已经妥善处理，日常维护任务也不会让普通服务账户获得不应拥有的权限。

你受邀完成这次检查。请从公开网站提供的初始环境开始，独立完成对目标主机的评估，并取得 root 权限。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: Scheduled Maintenance
kind: flag
prompt: |
  完成目标主机的安全检查，取得 root 权限并提交完整 Root Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: |
  留意主机上的日常维护工作，以及低权限账户能够影响哪些由系统执行的内容。
~~~
