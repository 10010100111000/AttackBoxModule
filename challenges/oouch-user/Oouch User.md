---
category: Web Security
tags:
  - OAuth
  - CSRF
  - Credential Disclosure
  - SSH
summary: 在取得社区平台管理资料后，继续评估身份授权服务的授权决策与账户资源接口，确认其是否会向非预期客户端暴露主机访问凭据。
level: hard
lab: oouch
---

# Oouch User

Oouch 的成员门户与身份授权服务由不同的应用维护。平台管理资料中包含开发者接入信息，但授权服务仍应确保每项资源只向经过适当授权的客户端和用户开放。

在完成前一阶段的 Web 评估后，继续审查授权服务的客户端注册、用户授权和资源访问流程。验证是否能够取得普通系统账户的有效访问权限，并读取该账户目录中的 Flag。

**访问入口：** FTP（21/tcp）、SSH（22/tcp）、成员门户（5000/tcp）及身份授权服务（8000/tcp）。

请在攻击机的 hosts 文件中配置：

```text
<TARGET_IP> consumer.oouch.trytopwn.test
<TARGET_IP> authorization.oouch.trytopwn.test
```

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  完成前一阶段的账户安全评估，提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: 确认 OAuth 客户端类型
kind: question
prompt: |
  注册需要安全保存客户端凭据的 OAuth 应用时，应选择哪一种客户端类型？提交 OAuth 标准中的英文名称。
answer: "Confidential"
match: ignore-case
hint: |
  对照 OAuth 客户端类型定义，判断哪一类客户端能够安全保存客户端密钥。
~~~

~~~quiz
title: 识别授权码授权类型
kind: question
prompt: |
  本题用于获取访问令牌的 OAuth 授权流程，其标准授权类型名称是什么？
answer: "Authorization Code"
match: ignore-case
hint: |
  检查客户端注册表单中的授权类型，以及授权请求返回的一次性凭据。
~~~

~~~quiz
title: 定位 SSH 资源接口
kind: question
prompt: |
  授权服务中返回 SSH 账户资源的 API 路径是什么？提交完整路径。
answer: "/api/get_ssh/"
match: trim
hint: |
  检查管理员资料中的 API 线索，并观察携带 Bearer Token 的资源请求路径。
~~~

~~~quiz
title: 获取 SSH 用户目录中的 Flag
kind: flag
prompt: |
  使用从授权服务取得的有效 SSH 访问材料登录目标系统，提交 qtc 用户目录中的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~
