---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 使用 POP3 协议完成独立邮箱认证，并检索服务器保留的历史邮件。
tags:
  - POP3
  - Credential Auditing
---
# 旧式邮箱检索

Northstar 的一项旧邮件客户端仍使用 POP3 收取消息。该入口没有随邮件系统迁移而关闭，需要重新检查其认证强度和邮件访问范围。

请识别 POP3 服务，进行有限范围的凭据审计，并使用 POP3 命令或客户端读取邮箱消息。

~~~quiz
title: POP3 邮件标记
kind: flag
prompt: 提交你通过 POP3 检索到的邮件正文标记值。
answer: "TTP{footprinting_pop3_9a31e6}"
hint: 注意 POP3 与 IMAP 的协议交互不同；成功认证后需要检索邮箱中的消息。
match: trim
~~~
