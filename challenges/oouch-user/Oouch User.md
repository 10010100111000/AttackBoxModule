---
category: Linux Fundamentals
tags:
  - OAuth
  - CSRF
  - SSH
summary: Authorization 不仅负责登录，还向已授权应用提供账户资源。检查授权范围与资源接口返回的数据，确认身份资料是否包含不该交给普通客户端的主机访问凭据。
level: hard
lab: oouch
---

Oouch 的 Authorization 服务保存用户资料，并通过 OAuth 资源接口向已授权应用提供数据。请从靶机初始状态开始，调查管理员授权流程、应用注册与资源访问之间的关系。

最终取得 qtc 的 SSH 私钥，通过公开 SSH 服务登录目标账户，并提交其个人目录中的 user.txt 内容。

先将靶机 IP 分别映射到 `consumer.oouch.test` 和 `auth.oouch.test`。

Consumer： `http://consumer.oouch.test:5000/`
Authorization： `http://auth.oouch.test:8000/`

~~~quiz
title: OAuth 应用使用的授权类型
kind: question
prompt: |
  Oouch Consumer 的 OAuth 客户端使用哪一种授权类型？
answer: "Authorization Code"
match: trim
hint: |
  查看 Authorization 中已注册的 Consumer 应用详情，确认其配置的授权类型。
~~~

~~~quiz
title: Authorization 提供 SSH 资料的资源接口
kind: question
prompt: |
  哪个 API 路径会返回当前授权用户的 SSH 连接资料？
answer: "/api/get_ssh/"
match: trim
hint: |
  对比普通用户资料接口与需要返回主机连接信息的资源接口。
~~~

~~~quiz
title: 取得 SSH 用户 Flag
kind: flag
prompt: |
  使用从 Authorization 资源接口取得的 SSH 凭据登录 qtc，提交其个人目录中 user.txt 的完整内容。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
hint: |
  检查 OAuth 访问令牌实际允许读取的资源，以及返回资料中是否包含可用于 SSH 身份验证的内容。
~~~
