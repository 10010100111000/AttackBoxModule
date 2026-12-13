---
category: Web Security
tags:
  - OAuth
  - CSRF
  - SSH
summary: Oouch 使用独立的身份授权服务管理第三方应用及成员资源。检查授权流程和资源访问控制，判断是否能够取得目标系统的用户访问权限。
level: hard
lab: oouch
---

# Oouch User

Oouch 为社区成员提供第三方身份授权服务，允许外部应用注册客户端并申请访问用户资源。该服务也保存着成员连接主机所需的账户资料。

从目标公开服务开始评估授权流程和资源访问控制，确认敏感凭据是否可能被非预期客户端取得，并验证这些凭据能否用于登录系统。

**入口：** `http://<靶机IP>:5000/`

~~~quiz
title: 确认 OAuth 客户端类型
kind: question
prompt: |
  能够安全保存客户端凭据的 OAuth 客户端类型是什么？提交标准英文名称。
answer: "Confidential"
match: ignore-case
~~~

~~~quiz
title: 识别授权码授权类型
kind: question
prompt: |
  本题用于获取访问令牌的 OAuth 授权流程，其标准名称是什么？
answer: "Authorization Code"
match: ignore-case
~~~

~~~quiz
title: 定位 SSH 资源接口
kind: question
prompt: |
  授权服务中返回 SSH 账户资源的 API 路径是什么？提交完整路径。
answer: "/api/get_ssh/"
match: trim
~~~

~~~quiz
title: 获取 SSH 用户目录中的 Flag
kind: flag
prompt: |
  使用取得的 SSH 访问凭据登录目标系统，提交 qtc 用户目录中的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~
