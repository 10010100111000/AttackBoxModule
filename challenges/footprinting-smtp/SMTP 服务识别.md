---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 检查 SMTP 网关的 ESMTP 能力、收件人验证行为和中继访问控制，确认未认证客户端能够枚举哪些邮件信息。
tags:
  - SMTP
  - Service Enumeration
  - Email Security
---
# 邮件传输入口

Northstar 保留了一台用于接收业务邮件的 SMTP 网关。迁移复核需要确认网关是否泄露有效邮箱信息，以及未认证客户端能否借助该服务向外部域投递邮件。网关还保留了一个遗留审计收件人 \`audit@northstar.ttp\`，其拒绝响应需要单独核查。

请检查 SMTP 欢迎响应与 ESMTP 能力，验证收件人查询行为，检查审计收件人的策略响应，并确认服务器是否允许未认证的外部中继。

~~~quiz
title: SMTP 欢迎响应
kind: question
prompt: 建立 TCP 连接后，SMTP 服务器首先返回的三位状态码是什么？
answer: "220"
hint: 观察客户端发送任何命令之前服务器主动发送的响应。
match: trim
~~~

~~~quiz
title: SMTP 扩展协议
kind: question
prompt: 欢迎响应中声明的邮件传输协议类型是什么？
answer: "ESMTP"
hint: 检查服务器 Banner 中 SMTP 前面的扩展协议标识。
match: trim
~~~

~~~quiz
title: EHLO 能力
kind: question
prompt: EHLO 能力列表中，允许客户端流水线发送命令的扩展能力名称是什么？
answer: "PIPELINING"
hint: 查看 EHLO 返回的 250- 多行能力列表。
match: trim
~~~

~~~quiz
title: 有效邮箱验证响应
kind: question
prompt: 对已配置的 guest 邮箱执行 VRFY 时，服务器返回的状态码是什么？
answer: "252"
hint: Postfix 对已配置邮箱返回 252，表示无法完全确认但会尝试投递；与未知邮箱的 550 响应对比。
match: trim
~~~

~~~quiz
title: 未知邮箱验证响应
kind: question
prompt: 对不存在的 missing-user 邮箱执行 VRFY 时，服务器返回的状态码是什么？
answer: "550"
hint: 对比有效与无效收件人的 VRFY 响应。
match: trim
~~~

~~~quiz
title: 审计收件人地址
kind: question
prompt: 哪个遗留收件人会触发自定义的审计策略拒绝响应？
answer: "audit@northstar.ttp"
hint: 使用 MAIL FROM 后，对题面给出的审计收件人执行 RCPT TO。
match: trim
~~~

~~~quiz
title: 外部中继边界
kind: question
prompt: 未认证客户端尝试向外部域发送邮件时，服务器返回的拒绝原因短语是什么？
answer: "Relay access denied"
hint: 使用本地域发件人和外部域收件人测试 RCPT TO。
match: trim
~~~

~~~quiz
title: SMTP 网关标记
kind: flag
prompt: 提交对 audit@northstar.ttp 执行 RCPT TO 时，服务器拒绝响应中包含的完整标记值。
answer: "TTP{footprinting_smtp_4d81a7}"
hint: 该标记不在 SMTP Banner 中；检查遗留审计收件人的自定义拒绝响应。
match: trim
~~~
