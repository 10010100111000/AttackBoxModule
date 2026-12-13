---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - Path Traversal
  - SSH
  - Sudo
summary: "从发布文档到维护服务器，项目团队如何分工？"
level: medium
lab: previous
---

# 项目运营

PreviousJS 为开发者整理了项目文档。公开首页介绍项目，登录后的文档区提供更详细的开发资料。

访问入口为 `http://previous.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 文档门户
kind: flag
prompt: |
  提交受保护文档门户展示的完整 Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
~~~

~~~quiz
title: 下载服务
kind: flag
prompt: |
  提交与下载服务对应的完整 Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
~~~

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{ybwoppvfwgcv5ey3}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
~~~
