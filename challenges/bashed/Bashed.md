---
category: Linux Privilege Escalation
tags:
  - Web Shell
  - Sudo
  - Cron
summary: 开发团队准备移交一台旧服务器。检查公开站点与主机维护机制，确认普通服务账户是否能够影响系统权限。
level: easy
lab: bashed
---

一台用于展示开发项目的服务器即将移交给新的运维团队。交接清单上有一项尚未完成：确认旧的开发资源和日常维护机制不会给主机带来额外风险。

你受邀协助完成这次检查。请从公开网站开始，评估目标主机的安全状况，并分别取得 User 和 root 阶段的 Flag。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  完成对公开站点的检查，取得 Web 服务账户对应的 User Flag，并提交完整值。
answer: "TTP{wwbukzq7xisxgmmf}"
match: trim
hint: |
  留意开发团队留下的公开资料，以及网站中是否还保留着不属于正式业务的功能。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  完成主机权限边界检查，取得 root 权限并提交完整 Root Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: |
  检查主机维护机制的执行身份，以及低权限账户能够影响的内容。
~~~
