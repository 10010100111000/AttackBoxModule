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
