---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - Path Traversal
  - SSH
  - Sudo
summary: 核对 PreviousJS 的文档访问、示例下载和主机维护权限。
level: medium
lab: previous
---

PreviousJS 提供产品介绍、开发文档和示例下载。开发人员维护站点，管理员负责基础设施。

请分别提交文档门户、下载服务、普通用户和系统管理员的 Flag。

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
