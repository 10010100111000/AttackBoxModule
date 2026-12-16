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

“这台机器还有人在维护吗？”

“没有吧，开发团队去年就搬走了。”

“那网站为什么还开着？”

“这个嘛……可能忘了关。”

交接会议就这样结束了。你接过服务器地址，决定亲自看看这台被大家遗忘的旧机器。

**访问入口：** `http://<靶机IP>:80/`。

本题从全新靶机实例开始，在同一台主机上完成 Web 服务账户访问和本地权限审查，分别提交 User Flag 与 Root Flag。

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  提交 arrexel 用户主目录中保存的完整 User Flag。
answer: "TTP{wwbukzq7xisxgmmf}"
match: trim
hint: |
  阅读开发团队留下的公开项目资料，找到仍在服务器上提供的浏览器命令工具，并确认它实际使用的系统身份。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标容器内 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: |
  取得 www-data 执行能力后，检查 sudo 授权和 scriptmanager 能访问的维护目录。观察脚本与 root 所有的输出文件之间的关系，以及文件更新时间。
~~~
