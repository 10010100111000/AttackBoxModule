---
category: Linux Privilege Escalation
tags:
  - Cron
  - Shared Library Hijacking
  - Path Traversal
  - Password Cracking
  - SSH
summary: 开发团队的图像处理任务以高权限定期运行，检查它与可写工作目录之间的信任关系。
level: easy
lab: titanic
---

Titanic Ocean Lines 的开发环境包含一套独立的代码托管服务，以及一个负责整理图片元数据的本机任务。

从公开预订服务取得初始访问后，继续检查开发账户、定时任务和图像处理程序之间的权限边界，最终取得目标系统的最高权限。

**访问入口：** http://titanic.htb/

~~~quiz
title: 获取开发者账户的 Flag
kind: flag
prompt: |
  完成初始访问并取得 developer 账户的完整 Flag。
answer: "TTP{m6q2r7v4k3p5t2a6}"
match: trim
~~~

~~~quiz
title: 获取目标系统 Root Flag
kind: flag
prompt: |
  提交通过最高权限访问取得的完整 Root Flag。
answer: "TTP{z5b3n7w2c4f6h2k5}"
match: trim
~~~
