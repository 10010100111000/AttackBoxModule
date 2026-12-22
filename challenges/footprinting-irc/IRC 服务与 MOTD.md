---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 检查一项遗留 IRC 服务，完成客户端注册并读取服务器公开的 MOTD 信息。
tags:
  - IRC
  - Service Enumeration
  - Information Disclosure
---
# 遗留聊天网络

Northstar 仍保留一台供旧式监控客户端使用的 IRC 服务器。该服务目前允许普通客户端连接，服务器公告内容尚未经过安全复核。

请识别 IRC 服务，完成基本客户端注册，查询服务器 MOTD，并检查公开公告中是否包含额外的运维信息。

~~~quiz
title: IRC 公告标记
kind: flag
prompt: 提交你从 IRC 服务器 MOTD 响应中取得的完整标记值。
answer: "TTP{footprinting_irc_8a41d2}"
hint: IRC 客户端连接后需要先发送 NICK 和 USER 完成注册，再查询 MOTD。
match: trim
~~~
