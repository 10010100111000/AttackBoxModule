---
category: Web Security
tags:
  - CSRF
  - OAuth
summary: Oouch 是一个面向社区成员的在线平台。请独立评估目标主机，寻找获取普通系统用户权限的途径。
level: hard
lab: oouch
---

# Oouch User

Oouch 是一个面向社区成员的在线平台。请从目标主机的初始状态开始独立进行安全评估，寻找获取普通系统用户权限的途径，并提交 User Flag。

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
