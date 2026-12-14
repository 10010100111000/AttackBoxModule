---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - Path Traversal
  - SSH
  - Sudo
summary: PreviousJS is a small framework with a protected documentation portal and a host maintained by its developer. Trace the trust boundaries from the public site to the system administrator.
level: medium
lab: previous
---

PreviousJS provides a public product site, developer documentation and downloadable examples. Its host is maintained by a developer account, while infrastructure tasks are delegated through a restricted administrative workflow.

There are four independently graded stages on this single target. Complete the objectives you discover; no artificial unlock sequence is imposed.

**Access:** Start from the assigned target's initial state. Independently discover its exposed services and public application entry. If an HTTP response reveals a hostname, inspect the response and resolve only the hostname actually observed. The Challenge does not provide a hostname, port inventory or SSH service details.

~~~quiz
title: 获取文档门户的 Flag
kind: flag
prompt: |
  提交受保护文档门户展示的完整 Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
~~~

~~~quiz
title: 获取下载服务的 Flag
kind: flag
prompt: |
  提交通过下载功能读取到的完整 Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
~~~

~~~quiz
title: 获取 Linux 普通用户的 Flag
kind: flag
prompt: |
  通过真实 SSH 登录取得普通 Linux 用户的完整 Flag。
answer: "TTP{ybwoppvfwgcv5ey3}"
match: trim
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  利用 Terraform 的权限边界获得 Root 权限，并提交 Root Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
~~~
