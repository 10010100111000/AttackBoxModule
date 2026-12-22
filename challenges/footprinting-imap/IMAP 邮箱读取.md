---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 对 IMAP 邮箱执行认证与邮件读取，确认一个独立邮箱中可访问的历史消息。
tags:
  - IMAP
  - Credential Auditing
---
# 邮箱归档检查

邮件团队需要复核一份遗留邮箱的访问控制。该邮箱仍然保留历史消息，但当前凭据是否符合常见口令安全要求尚未确认。

请识别 IMAP 服务，使用有限的常见凭据候选进行审计，并通过 IMAP 协议完成邮箱登录和邮件读取。

~~~quiz
title: IMAP 邮件标记
kind: flag
prompt: 提交你从 IMAP 邮箱消息正文中取得的完整标记值。
answer: "TTP{footprinting_imap_7c20b5}"
hint: 先确认 IMAP 服务和认证机制，再检查邮箱中的文件夹与消息。
match: trim
~~~
