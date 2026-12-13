---
category: Web Security
tags:
  - OAuth
  - CSRF
summary: Oouch 社区平台提供第三方身份关联功能。检查账户连接流程是否存在安全问题，以及它是否可能影响其他用户的账户。
level: hard
lab: oouch
---

# Oouch Web

Oouch 是一个提供成员账户和外部身份登录功能的社区平台。成员可以将第三方身份关联到现有账户，管理员也会处理用户提交的反馈。

调查公开站点及其身份连接流程，判断账户关联操作是否可能被滥用，并尝试访问受保护的管理资料。

**入口：** `http://consumer.oouch.trytopwn.test:5000/`

将靶机 IP 添加到攻击机的 hosts 文件，使两个应用域名都解析到目标：

```text
<TARGET_IP> consumer.oouch.trytopwn.test
<TARGET_IP> authorization.oouch.trytopwn.test
```

~~~quiz
title: 识别成员门户使用的 Web 框架
kind: question
prompt: |
  FTP 公共说明文件指出，负责成员门户的 Web 框架是什么？提交标准产品名称。
answer: "Flask"
match: ignore-case
hint: |
  检查公开文件传输服务提供的项目说明。
~~~

~~~quiz
title: 确认身份连接回调
kind: question
prompt: |
  成员门户处理外部身份连接结果的 HTTP 路径是什么？提交完整路径。
answer: "/oauth/connect/token"
match: trim
hint: |
  启动外部账户连接，并检查授权服务返回到成员门户的请求 URL。
~~~

~~~quiz
title: 识别 OAuth 请求状态参数
kind: question
prompt: |
  OAuth 授权请求中，用于关联授权请求与回调、防止跨站请求伪造的标准参数是什么？
answer: "state"
match: trim
hint: |
  检查授权请求的查询参数，并结合 OAuth 2.0 的 CSRF 防护机制。
~~~

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~
