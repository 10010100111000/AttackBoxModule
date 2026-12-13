---
category: Linux Fundamentals
tags:
  - OAuth
  - CSRF
  - SSH
summary: Oouch 的身份服务向已授权客户端提供用户资源，其中包含用于连接主机的账户资料。检查 OAuth 授权与资源访问的边界，取得目标 Linux 用户的访问权限。
level: hard
lab: oouch
---

Oouch 将社区成员门户与独立的身份授权服务分开部署。成员可以使用外部身份登录社区，已注册的应用也可以通过授权流程访问身份服务提供的用户资源。平台同时开放 SSH 服务，用于维护目标系统中的用户账户。

请从公开服务开始，检查应用之间的授权关系和用户资源的访问范围，取得目标 Linux 用户的 SSH 访问权限，并提交管理员资料区域与该用户目录中的 Flag。

~~~quiz
title: OAuth 应用使用的授权类型
kind: question
prompt: |
  Oouch Consumer 的 OAuth 客户端使用哪一种授权类型？
answer: "Authorization Code"
match: trim
~~~

~~~quiz
title: Authorization 提供 SSH 资料的资源接口
kind: question
prompt: |
  哪个 API 路径会返回当前授权用户的 SSH 连接资料？
answer: "/api/get_ssh/"
match: trim
~~~

~~~quiz
title: 管理员专属资料区中的 Flag
kind: flag
prompt: |
  取得管理员专属资料区的访问权限后，提交页面中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: 取得 SSH 用户 Flag
kind: flag
prompt: |
  使用从 Authorization 资源接口取得的 SSH 凭据登录 qtc，提交其个人目录中 user.txt 的完整内容。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~
