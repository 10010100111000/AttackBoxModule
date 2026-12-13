---
category: Web Security
tags:
  - CSRF
  - OAuth
summary: Oouch 社区平台提供成员账户与在线服务。请独立评估目标主机，确认能否取得普通系统用户权限。
level: hard
lab: oouch
---

# Oouch User

Oouch 社区平台希望确认，外部攻击者能否通过其在线服务取得普通系统用户的访问权限。请独立调查目标主机，验证是否能够达到这一目标。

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
