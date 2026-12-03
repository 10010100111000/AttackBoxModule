---
summary: 从已取得的 Web 服务端访问继续调查员工账户、系统日志与内部项目审核流程。
level: medium
lab: cat
category: Linux Privilege Escalation
tags:
  - SSH
  - Linux Enumeration
  - Logs
  - Gitea
---

# Cat Operations

你已经在比赛网站的服务器上取得 Web 服务账户的命令执行能力。继续调查主机上的员工账户、数据库记录、系统日志和内部开发流程。

内部代码托管服务只监听本机地址；邮件由本机邮件服务处理，并未作为公网端口开放。请结合当前访问权限，调查员工如何提交内部项目供审核。

## 任务

1. 从数据库和系统日志中恢复员工账户凭据，取得 Axel 的 SSH 访问权限并提交 User Flag。
2. 调查内部项目审核流程，利用真实的 Gitea 漏洞取得 root 权限并提交 Root Flag。

~~~quiz
title: Staff User Flag
kind: flag
prompt: |
  通过数据库凭据与系统日志调查，取得 Axel 的 SSH 访问权限并提交 User Flag。
answer: "TTP{cat_user_placeholder}"
match: trim
~~~

~~~quiz
title: Internal Review Root Flag
kind: flag
prompt: |
  调查内部 Gitea 项目与管理员浏览器的审核流程，取得 root 权限并提交 Root Flag。
answer: "TTP{cat_root_placeholder}"
match: trim
~~~
