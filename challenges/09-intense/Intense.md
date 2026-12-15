---
category: Web Security
tags:
  - SQL Injection
  - SQLite
  - Session Forgery
  - Path Traversal
summary: 一个社区消息服务允许访客提交短消息，并公开提供应用源码供开发者参考。调查它的正常功能和管理界面，找出通往最终 Web 文件的路径。
level: hard
lab: intense
---

# 场景

一个社区消息服务允许访客账户登录、发布短消息，并提供应用源码下载。服务还包含一个用于查看应用日志的管理区域。

**访问入口：** http://靶机IP:8080/

请从公开页面和正常业务功能开始，检查请求与响应，结合应用提供的技术资料逐步分析其安全边界。

# 任务

评估该 Web 应用的安全性，最终读取应用主机上的目标文件并提交 Flag。

```quiz
title: Intense
kind: flag
prompt: |
  从社区消息服务的正常功能开始调查，利用真实的应用缺陷取得管理区域访问能力，并读取目标文件中的 Web Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: |
  先下载公开源码，沿着正常的消息提交流程检查输入如何进入 SQLite，并留意数据库错误是否会反映到响应中。取得管理员记录后，不要急着猜密码：继续检查登录后 Cookie 的结构与签名算法，确认它是否使用标准 HMAC。还要注意会话字段的解析顺序，以及管理日志查看功能如何处理用户提供的文件名。
```
