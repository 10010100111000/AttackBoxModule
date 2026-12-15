---
category: Web Security
tags:
  - Roundcube
  - Session Analysis
  - Credential Recovery
summary: 邮件系统的会话数据与邮箱账户之间存在关联。检查会话中保存的凭据如何被应用恢复。
level: easy
lab: outbound
---

# Outbound Mailbox

Outbound 使用 Webmail 管理员工邮件。请从公开入口独立开始，重新检查 Webmail 的安全边界，并调查应用会话与邮箱账户之间的关系，确认是否能够访问 Jacob 的邮箱记录。

**访问入口：** http://mail.outbound.test/

请将靶机 IP 映射到 `mail.outbound.test`。本题不依赖 Webmail Challenge 的完成记录或已有会话；需要从公开入口重新完成所需的 Web 利用和会话分析。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  完成 Webmail 执行阶段，提交邮件服务对应的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
hint: |
  从 Tyler 的正常 Webmail 登录开始，检查 Roundcube 设置图片上传流程中的请求参数与序列化数据处理。
~~~

~~~quiz
title: 获取 Jacob 邮箱迁移记录中的 Flag
kind: flag
prompt: |
  恢复 Jacob 的邮箱访问能力，提交迁移审计邮件正文中的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
hint: |
  利用 Web 执行能力后，检查 Roundcube 的数据库配置和 Session 表。注意 Session 中保存的密码字段并非直接可用的明文，应用自身提供的解密工具可以帮助分析它。
~~~
