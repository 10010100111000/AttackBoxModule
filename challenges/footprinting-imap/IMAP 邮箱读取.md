---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 审计一个遗留 IMAP 邮箱，枚举邮箱文件夹与邮件元数据，并读取归档文件夹中保留的历史消息。
tags:
  - IMAP
  - Credential Auditing
  - Email Enumeration
---
# 邮箱归档检查

邮件团队需要复核一份遗留邮箱的访问控制。该邮箱仍保留 INBOX 和独立的 Archive 文件夹，历史消息可能包含迁移期间留下的业务审计信息。

请识别 IMAP 服务与能力，使用给定邮箱凭据完成认证，枚举文件夹和邮件元数据，并读取归档消息。

~~~quiz
title: IMAP 协议能力
kind: question
prompt: CAPABILITY 响应中声明的基础 IMAP 协议版本标识是什么？
answer: "IMAP4rev1"
hint: 登录前执行 CAPABILITY，检查服务器支持的协议能力。
match: trim
~~~

~~~quiz
title: 归档文件夹
kind: question
prompt: 邮箱中保存历史审计消息的独立文件夹名称是什么？
answer: "Archive"
hint: 使用 LIST 命令枚举邮箱文件夹。
match: trim
~~~

~~~quiz
title: 归档消息数量
kind: question
prompt: 选择 Archive 文件夹后，服务器报告其中有多少封邮件？
answer: "1"
hint: SELECT Archive 后查看 EXISTS 响应。
match: trim
~~~

~~~quiz
title: 归档邮件主题
kind: question
prompt: Archive 文件夹中邮件的 Subject 字段内容是什么？
answer: "Mailbox access review"
hint: 对归档文件夹中的第一封邮件执行 FETCH。
match: trim
~~~

~~~quiz
title: 归档邮件 Message-ID
kind: question
prompt: 归档审计邮件的完整 Message-ID 是什么？
answer: "<guest-audit@northstar.ttp>"
hint: FETCH 邮件完整头部，查找 Message-ID 字段。
match: trim
~~~

~~~quiz
title: INBOX 邮件标记
kind: flag
prompt: 提交你从 INBOX 第一封邮件正文中取得的完整标记值。
answer: "TTP{footprinting_imap_7c20b5}"
hint: 认证后读取 INBOX 中的第一封邮件。
match: trim
~~~

~~~quiz
title: Archive 邮件标记
kind: flag
prompt: 提交你从 Archive 文件夹审计邮件正文中取得的完整标记值。
answer: "TTP{footprinting_imap_private_4c82d1}"
hint: LIST 枚举文件夹，SELECT Archive，再 FETCH 其中的邮件正文。
match: trim
~~~
