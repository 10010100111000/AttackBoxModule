---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 识别 SMTP 服务，通过 VRFY 响应差异枚举邮箱，并验证未认证外部中继拒绝。
tags:
  - SMTP
  - Service Enumeration
---
# 邮件网关枚举

Northstar 的邮件网关仍向未认证客户端开放 SMTP 会话。迁移复核需要确认服务器身份，并检查它是否会向外部访客泄露有效邮箱账户。

连接 TCP 25，检查服务器 Banner 与 ESMTP 能力。随后使用 SMTP 的 VRFY 命令枚举用户名，比较有效账户与不存在账户的响应差异。最后尝试向外部域投递邮件，确认未认证客户端是否会被允许充当开放中继。

~~~quiz
title: SMTP 网关主机名
kind: question
prompt: SMTP 欢迎 Banner 中声明的服务器主机名是什么？
answer: "mail.northstar.ttp"
hint: 直接连接 TCP 25，观察服务器在任何客户端命令之前发送的 220 欢迎响应。
match: trim
~~~

~~~quiz
title: 外部中继边界
kind: question
prompt: 未认证客户端向外部域发送邮件时，Postfix 是否接受外部收件人？
answer: "NO"
hint: 建立 SMTP 会话并依次发送 MAIL FROM 与指向外部域的 RCPT TO，检查服务器返回的状态码。
match: trim
~~~

~~~quiz
title: 中继拒绝状态码
kind: question
prompt: Postfix 拒绝未认证外部收件人时返回的 SMTP 增强状态码是什么？
answer: "5.7.1"
hint: 查看 RCPT TO 响应中的 554 增强状态码。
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
