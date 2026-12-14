---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Cron
  - FTP
  - SSH
summary: 俱乐部的自动化维护任务持续处理会员消息，但它们的执行身份与文件权限是否匹配？
level: hard
lab: crossfit
---

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。从公开 HTTP 入口开始，完成必要的网站访问、主机账户凭据恢复和 SSH 登录，再审计自动化维护任务、文件传输服务与归档流程，取得 Root Flag。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Root Flag。
answer: "TTP{dpnvk674ehot4lra}"
match: trim
~~~
