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

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。从公开 HTTP 入口开始，独立完成网站服务账户与普通系统账户阶段，再审计自动化维护任务、文件传输服务与归档流程，取得系统管理员权限。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交通过 IronPulse 网站业务流程取得的完整 Web Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
hint: 从会员留言和内部复核流程入手，观察目标内浏览器如何处理被记录的请求信息。
match: trim
hint: 从公开会员网站的留言与内部复核流程开始，确认网站服务账户的执行边界。
~~~

~~~quiz
title: 普通系统账户
kind: flag
prompt: |
  提交通过主机账户访问取得的完整 User Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
hint: 检查网站服务账户能够读取的部署资料，恢复普通账户凭据并确认 SSH 登录身份。
match: trim
hint: 完成 Web 阶段后，检查主机账户资料、部署配置与凭据恢复路径。
~~~

~~~quiz
title: 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Root Flag。
answer: "TTP{dpnvk674ehot4lra}"
hint: 检查消息处理程序如何把数据库中的收件人字段交给命令执行组件，再核对 root 定时归档任务对文件名和符号链接的处理。
match: trim
hint: 完成 Web 与 SSH 阶段后，继续审计自动化维护任务、数据库控制的消息处理流程及归档程序的权限边界。
~~~
