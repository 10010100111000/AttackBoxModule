---
category: Linux Fundamentals
tags:
  - XSS
  - Command Injection
summary: 客服人员需要处理访客的支持请求，请审查这条业务流程的身份边界。
level: medium
lab: htb-headless
---

Headless 支持团队会处理访客请求，并使用内部功能开展日常工作。请从普通支持请求开始，审查访客资料与内部操作之间的权限边界。

完成主机普通用户阶段的验证，提交对应的 Flag。

~~~quiz
title: 支持门户的主机用户
kind: flag
prompt: |
  请提交 Headless 服务器上普通系统用户持有的完整 User Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 观察请求资料在不同身份之间的流转与使用方式。
~~~
