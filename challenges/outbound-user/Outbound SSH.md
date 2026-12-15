---
category: Linux Fundamentals
tags:
  - Roundcube
  - Credential Recovery
  - SSH
summary: 邮箱账户与 Linux 主机账户使用不同的凭据。检查员工邮件是否包含独立的系统登录信息。
level: easy
lab: outbound
---

# Outbound SSH

Outbound 的 Webmail 与 Linux 主机使用不同的认证流程。请从公开 Webmail 入口独立开始，重新完成必要的应用利用和邮箱调查，再检查员工邮件中是否包含可用于主机登录的凭据。

**Web 入口：** http://mail.outbound.test/

**SSH 服务：** `mail.outbound.test:22`

请将靶机 IP 映射到 `mail.outbound.test`。本题不依赖其他 Challenge 的完成记录或预先取得的 SSH 会话。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  完成 Webmail 执行阶段，提交邮件服务对应的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
hint: |
  从 Tyler 的 Webmail 账户开始，检查 Roundcube 设置图片上传流程及其服务端处理方式。
~~~

~~~quiz
title: 获取 Jacob 邮箱迁移记录中的 Flag
kind: flag
prompt: |
  独立恢复 Jacob 的邮箱访问能力，提交迁移审计邮件正文中的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
hint: |
  结合 Roundcube 的数据库 Session 数据和应用解密工具，恢复 Jacob 的邮箱登录凭据，再检查他的收件箱。
~~~

~~~quiz
title: 获取 Jacob Linux 用户的 Flag
kind: flag
prompt: |
  从 Jacob 的邮箱中恢复独立的 SSH 登录凭据，通过 SSH 登录后提交 User Flag。
answer: "TTP{ie36nxbueaxhz7he}"
match: trim
hint: |
  不要假设 Webmail 密码就是 SSH 密码。检查 Jacob 收件箱中关于账户凭据轮换的邮件，确认其中提供的主机登录凭据。
~~~
