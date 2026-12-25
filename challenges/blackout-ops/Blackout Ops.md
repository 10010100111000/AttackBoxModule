---
category: Web Security
level: easy
lab: blackout-ops
summary: Blackout Ops 的事件响应平台开放了新一轮代理注册。值班人员会审查提交的证据，但这套流程真的可靠吗？
tags:
  - Web
  - Information Disclosure
  - File Upload
  - XSS
---

Blackout Ops 正在招募新的事件响应代理。注册账号、完成验证，然后进入控制台处理事件报告。

值班人员会自动检查你提交的证据。平台看起来很正规——至少界面是这么说的。

访问入口：`http://<靶机IP>:1337/`

~~~quiz
title: Administrator review
kind: flag
prompt: |
  通过管理员证据审查流程取得并提交受保护的 Flag。
answer: "TTP{n4v7c2p5x6m3r7ta}"
hint: |
  先了解 GraphQL 暴露了哪些账户信息，再检查证据上传在不同组件之间如何被解析。
match: trim
~~~
