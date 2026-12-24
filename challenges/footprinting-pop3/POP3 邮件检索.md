---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 审计遗留 POP3 邮箱，枚举邮件并检查 STLS 和明文 USER/PASS 认证边界。
tags:
  - POP3
  - Credential Auditing
  - Email Enumeration
---
# 旧式邮箱检索

Northstar 的一项旧邮件客户端仍使用 POP3 收取消息。邮箱保留了多封历史邮件，迁移复核要求确认客户端能够枚举邮件数量、消息大小和唯一标识，并完整读取归档内容。

请识别 POP3 服务，检查未认证 CAPA 响应中的 STLS 支持情况；随后使用邮箱凭据完成认证，检查邮箱状态与消息列表，并检索所有历史邮件。

~~~quiz
title: 邮箱消息数量
kind: question
prompt: 登录后执行 STAT，服务器报告邮箱中共有多少封邮件？
answer: "2"
hint: STAT 响应会返回消息数量和总字节数。
match: trim
~~~

~~~quiz
title: STLS 支持
kind: question
prompt: POP3 服务器是否在预认证 CAPA 响应中提供 STLS？
answer: "NO"
hint: 在未认证会话中执行 CAPA，检查 STLS 能力标识。
match: trim
~~~

~~~quiz
title: 明文 USER/PASS 边界
kind: question
prompt: 未建立 TLS 的 POP3 连接是否仍接受 USER/PASS 认证？
answer: "YES"
hint: 使用普通 TCP/110 连接发送 USER 和 PASS，不要执行 STLS。
match: trim
~~~

~~~quiz
title: 邮件列表命令
kind: question
prompt: 哪个 POP3 命令用于列出邮箱中每封邮件的编号和大小？
answer: "LIST"
hint: 在认证后查看每封消息的大小信息。
match: trim
~~~

~~~quiz
title: 唯一标识命令
kind: question
prompt: 哪个 POP3 命令用于获取每封邮件的唯一标识符？
answer: "UIDL"
hint: 该命令返回消息编号与唯一标识符的对应关系。
match: trim
~~~

~~~quiz
title: 邮件检索命令
kind: question
prompt: 哪个 POP3 命令用于按消息编号读取邮件完整内容？
answer: "RETR"
hint: 使用 RETR 1 和 RETR 2 检索邮箱中的两封邮件。
match: trim
~~~

~~~quiz
title: 第二封邮件主题
kind: question
prompt: 第二封归档邮件的 Subject 字段内容是什么？
answer: "Secondary mailbox audit"
hint: 检索第二封邮件并查看邮件头部。
match: trim
~~~

~~~quiz
title: 原有邮件标记
kind: flag
prompt: 提交你从第一封 POP3 邮件正文中取得的完整标记值。
answer: "TTP{footprinting_pop3_9a31e6}"
hint: 使用 RETR 读取第一封邮件。
match: trim
~~~

~~~quiz
title: 第二封邮件标记
kind: flag
prompt: 提交你从第二封 POP3 邮件正文中取得的完整标记值。
answer: "TTP{footprinting_pop3_private_8b31e5}"
hint: 使用 UIDL 确认消息列表，再通过 RETR 读取第二封邮件。
match: trim
~~~
