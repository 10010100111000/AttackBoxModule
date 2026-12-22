---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 检查一处公开邮件传输入口，识别 SMTP 服务信息及其对外返回的协议响应。
tags:
  - SMTP
  - Service Enumeration
---
# 邮件传输入口

Northstar 保留了一台用于接收业务邮件的 SMTP 网关。运维记录只说明该服务仍对外开放，并未说明当前 Banner 是否泄露了不必要的部署信息。

请识别 SMTP 服务并检查连接建立后的协议响应，确认服务向未认证客户端公开了哪些信息。

~~~quiz
title: SMTP 服务标记
kind: flag
prompt: 提交你从 SMTP 服务响应中取得的完整标记值。
answer: "TTP{footprinting_smtp_4d81a7}"
hint: 建立 TCP 连接后，先观察服务器主动发送的欢迎响应，再检查 SMTP 会话结束行为。
match: trim
~~~
