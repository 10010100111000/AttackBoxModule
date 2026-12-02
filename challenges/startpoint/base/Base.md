---
category: Linux Privilege Escalation
tags:
  - Web
  - Linux
summary: 一座看似平静的文件托管站点，通往系统深处的门可能不止一扇。
level: medium
lab: base
---

Base 提供公开的文件托管展示页面，同时运行着账户登录和文件管理功能。你的目标不止于网页：这台 Linux 主机上还有普通用户和系统管理员两层权限边界。

**访问方式：** 启动靶机后，通过浏览器访问 `http://<靶机IP>/`（HTTP 80）。目标同时开放 SSH 服务（TCP 22）；初始不提供登录凭据。

~~~quiz
title: 获取 Base 普通用户的 Flag
kind: flag
prompt: |
  在 Base 主机上取得普通系统用户的 Flag，并提交完整内容。
answer: "ATB{b4s3_u53r_fl4g_f0r_t35t1ng}"
match: trim
~~~

~~~quiz
title: 获取 Base 系统管理员的 Flag
kind: flag
prompt: |
  继续调查这台主机，取得系统最高权限范围内的 Flag 并提交。
answer: "ATB{b4s3_r00t_fl4g_f0r_t35t1ng}"
match: trim
~~~
