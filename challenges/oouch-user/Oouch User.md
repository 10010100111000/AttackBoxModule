---
category: Linux Fundamentals
tags:
  - CSRF
  - OAuth
  - SSH
summary: 社区门户与独立身份服务共享账户资料。继续调查授权流程，确认外部身份服务究竟向已注册应用开放了哪些账户资源。
level: hard
lab: oouch
---

# Oouch User

Oouch 的两个 Web 应用分别负责成员账户和身份授权。授权服务还保存着用户连接主机所需的资料。

从公开服务开始，完成身份关联与授权流程，取得能够访问目标主机的用户凭据，并通过正常的 SSH 服务验证访问权限。

**访问入口：** FTP（21/tcp）、Web（5000/tcp、8000/tcp）和 SSH（22/tcp）。请将 `consumer.oouch.trytopwn.test` 与 `authorization.oouch.trytopwn.test` 映射到靶机 IP。

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: 获取 SSH 用户目录中的 Flag
kind: flag
prompt: |
  使用获得的正常 SSH 用户访问权限，提交该用户目录中的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~
