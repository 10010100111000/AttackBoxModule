---
category: Linux Fundamentals
tags:
  - Network Services
summary: 遗落在日常运维中的几份资料，也许比一扇紧锁的数据库大门更值得留意。
level: easy
lab: funnel
---

Funnel 的运维团队同时维护文件传输、远程登录和数据库服务。公开网络上的服务看起来并不复杂，但一份遗留的业务资料可能改变你对整台主机的认识。

**访问方式：** 启动靶机后，使用攻击机访问目标 IP，对开放的网络服务进行常规探测。本题不提供 HTTP 网站入口。

```quiz
title: 获取内部数据库中的 Flag
kind: flag
prompt: |
  从目标提供的网络服务开始调查，找到内部数据库中保存的 Flag，并提交完整内容。
answer: "TTP{4jqp6sz6nw6hi2kk}"
match: trim
```
