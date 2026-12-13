---
category: Web Security
tags:
  - OAuth
  - CSRF
  - SSH
summary: Oouch 的身份授权服务负责管理第三方应用的授权及成员资源。检查授权流程和资源访问控制，确认是否能够取得目标系统的用户访问权限。
level: hard
lab: oouch
---

# Oouch User

Oouch 使用独立的身份授权服务管理成员身份和第三方应用。管理员资料中还保存着开发者接入信息，而授权服务提供的账户资源不应被未经授权的客户端访问。

继续评估授权服务，检查客户端注册、用户授权和资源接口。尝试取得有效的系统账户访问凭据，并读取用户目录中的 Flag。

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: 确认 OAuth 客户端类型
kind: question
prompt: |
  能够安全保存客户端凭据的 OAuth 客户端类型是什么？提交标准英文名称。
answer: "Confidential"
match: ignore-case
hint: |
  对照 OAuth 客户端类型定义，区分能够保密客户端密钥与无法安全保存密钥的客户端。
~~~

~~~quiz
title: 识别授权码授权类型
kind: question
prompt: |
  本题用于获取访问令牌的 OAuth 授权流程，其标准名称是什么？
answer: "Authorization Code"
match: ignore-case
hint: |
  检查客户端注册配置，以及授权服务返回的一次性授权凭据。
~~~

~~~quiz
title: 定位 SSH 资源接口
kind: question
prompt: |
  授权服务中返回 SSH 账户资源的 API 路径是什么？提交完整路径。
answer: "/api/get_ssh/"
match: trim
hint: |
  检查授权服务的资源接口，并观察携带 Bearer Token 的请求路径。
~~~

~~~quiz
title: 获取 SSH 用户目录中的 Flag
kind: flag
prompt: |
  使用取得的 SSH 访问凭据登录目标系统，提交 qtc 用户目录中的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~
