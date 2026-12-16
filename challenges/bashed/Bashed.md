---
category: Linux Privilege Escalation
tags:
  - Web Shell
  - Sudo
  - Cron
summary: 一台开发服务器准备交接。旧工具还在，维护任务也还在，至于它们是否应该继续留在这里，就没人说得清了。
level: easy
lab: bashed
---

这台服务器原本属于开发团队。团队搬走以后，网站还在运行，服务器也没有关机。交接清单上只写着一句话：

“旧东西应该都清理过了。”

你受邀来做最后一次检查。看起来，这份清单写得有些过于乐观。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  提交本题对应的完整 User Flag。
answer: "TTP{wwbukzq7xisxgmmf}"
match: trim
hint: |
  留意开发团队留下的公开资料，以及网站中是否还保留着不属于正式业务的功能。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交本题对应的完整 Root Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: |
  检查主机维护机制的执行身份，以及低权限账户能够影响的内容。
~~~
