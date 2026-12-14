---
category: Web Security
tags:
  - SQLi
summary: Daily Blogs 提供账户恢复服务。检查这项公开功能在处理账户信息时是否遵守预期的隐私边界。
level: hard
lab: usage
---

Daily Blogs 允许访客提交账户邮箱以申请恢复服务。系统会根据请求返回处理结果。请从靶机初始状态开始，直接访问公开 Web 入口并检查其重定向，按实际响应识别公开站点主机名。熟悉正常账户恢复流程后，评估服务如何处理用户提交的信息，以及这些响应是否会暴露超出预期的数据。题面不预先提供隐藏管理主机名或后台会话。

**访问入口：** http://<靶机IP>:80/。如收到重定向，再将响应中发现的 usage.trytopwn.test 映射到靶机 IP。

~~~quiz
title: Blind Recovery
kind: flag
prompt: |
  提交账户记录中保存的完整数据库 Flag。
answer: "TTP{e5m776ewghhlzoen}"
match: trim
~~~
