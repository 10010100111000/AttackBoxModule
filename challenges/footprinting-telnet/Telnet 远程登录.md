---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 检查一项遗留的明文远程登录服务，审计常见账户凭据并读取登录后可访问的维护资料。
tags:
  - Telnet
  - Credential Auditing
  - Remote Access
---
# 遗留远程登录入口

Northstar 的一台旧式维护主机仍然开放 Telnet。该协议不会像 SSH 一样保护会话内容，运维团队希望确认当前账户策略和远程访问范围。

请识别 Telnet 服务，使用有限的常见凭据候选进行认证审计，并检查成功登录后该账户能够读取的维护资料。

~~~quiz
title: Telnet 维护标记
kind: flag
prompt: 提交你通过 Telnet 会话读取的完整标记值。
answer: "TTP{footprinting_telnet_4f82b9}"
hint: 先确认远程登录服务类型，再进行有限的凭据审计；注意该协议不会加密登录会话。
match: trim
~~~
