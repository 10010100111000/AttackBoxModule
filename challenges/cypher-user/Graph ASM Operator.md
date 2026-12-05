---
category: Linux Fundamentals
tags:
  - Command Injection
  - SSH
summary: 工作区服务与本地操作账户之间存在一条值得调查的信任边界。
level: medium
lab: cypher
---

Graph ASM 的工作区已经向你开放。先确认工作区记录中的识别信息，再继续评估后端服务与主机环境，确认服务进程能够访问哪些本地资源，以及这些资源是否暴露了其他账户的访问凭据。

完成从 Web 工作区到普通 Linux 用户的整个过程，提交两个阶段的 Flag。

**访问入口：** http://<靶机IP>/

~~~quiz
title: 获取 Graph ASM 工作区的 Flag
kind: flag
prompt: |
  提交登录后 Graph ASM 工作区中显示的完整 Flag。
answer: "TTP{l0g1n_byp4ss_w0rk5}"
match: trim
~~~

~~~quiz
title: 获取普通 Linux 用户的 Flag
kind: flag
prompt: |
  提交普通 Linux 用户账户持有的完整 Flag。
answer: "TTP{h1st0ry_h4s_s3cr3ts}"
match: trim
~~~
