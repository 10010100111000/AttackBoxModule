---
category: Linux Fundamentals
tags:
  - CSRF
  - OAuth
  - SSH
summary: Oouch 的身份授权服务提供账户资料与 SSH 连接信息。检查授权确认流程及资源接口的访问边界。
level: hard
lab: oouch
---

# Oouch User

Oouch 社区平台同时运行成员门户和身份授权服务。请Oouch 社区平台同时提供成员门户与身份授权服务。调查账户关联、授权流程和用户资源接口之间的访问边界，确认授权结果是否暴露了可用于主机访问的身份材料，并取得普通 Linux 用户权限。

~~~quiz
title: 获取管理员资料 Web Flag
kind: flag
prompt: |
  提交通过账户关联流程访问受保护管理员资料后取得的完整 Web Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
hint: |
  先检查成员账户与外部身份的关联过程，再确认关联后的账户能够访问哪些受保护资料。
~~~

~~~quiz
title: 确认 OAuth 客户端类型
kind: question
prompt: |
  能够安全保存客户端凭据的 OAuth 客户端类型是什么？提交标准英文名称。
answer: "Confidential"
match: ignore-case
hint: |
  查看授权服务的应用注册表单。比较能够安全保存 client secret 的服务端应用与无法安全保存密钥的客户端。
~~~

~~~quiz
title: 识别授权码授权类型
kind: question
prompt: |
  本题用于获取访问令牌的 OAuth 授权流程，其标准名称是什么？
answer: "Authorization Code"
match: ignore-case
hint: |
  观察授权请求中的 response_type，以及授权服务返回给 Redirect URI 的内容。注意区分授权码与最终访问令牌。
~~~

~~~quiz
title: 定位 SSH 资源接口
kind: question
prompt: |
  授权服务中返回 SSH 账户资源的 API 路径是什么？提交完整路径。
answer: "/api/get_ssh/"
match: trim
hint: |
  检查管理员资料中关于开发者应用和 API 的说明，再观察授权令牌可访问的用户资源接口。
~~~

~~~quiz
title: 获取 SSH 用户目录中的 Flag
kind: flag
prompt: |
  使用取得的 SSH 访问凭据登录目标系统，提交 qtc 用户目录中的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
hint: |
  重点检查授权服务是否把 SSH 私钥作为普通用户资源返回。取得凭据后，先确认 SSH 公钥认证对应的 Unix 用户，再读取该用户自己的 Flag。
~~~
