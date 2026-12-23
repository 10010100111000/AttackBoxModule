---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 识别 SMTP 服务，并通过 VRFY 响应差异枚举有效邮箱账户。
tags:
  - SMTP
  - Service Enumeration
---
# 邮件网关枚举

Northstar 的邮件网关仍向未认证客户端开放 SMTP 会话。迁移复核需要确认服务器身份，并检查它是否会向外部访客泄露有效邮箱账户。

连接 TCP 25，检查服务器 Banner 与 ESMTP 能力。随后使用 SMTP 的 VRFY 命令枚举用户名。题目提供了候选用户名列表；注意比较有效账户与不存在账户的响应差异。

~~~quiz
title: SMTP 网关主机名
kind: question
prompt: SMTP 欢迎 Banner 中声明的服务器主机名是什么？
answer: "mail.northstar.ttp"
hint: 直接连接 TCP 25，观察服务器在任何客户端命令之前发送的 220 欢迎响应。
match: trim
~~~

~~~quiz
title: 有效邮箱账户
kind: question
prompt: 使用 VRFY 枚举后，哪个候选用户名被服务器识别为有效账户？
answer: "guest"
hint: 使用 smtp-user-enum 的 VRFY 模式和提供的 footprinting-wordlist.txt。注意服务器对有效与无效账户返回的状态码并不相同。
match: trim
~~~
