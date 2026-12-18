---
category: Web Security
tags:
  - SQLi
  - Authentication Bypass
  - Path Traversal
summary: 社区消息服务公开提供应用源码，并设有登录后的管理区域。检查消息提交流程、身份验证和管理功能之间的安全边界。
level: hard
lab: intense
---

# 场景

一个社区消息服务允许访客账户登录、发布短消息，并提供应用源码下载。服务还包含一个用于查看应用日志的管理区域。

**访问入口：** `http://<靶机 IP>:8080/`

请从公开页面和正常业务功能开始，检查请求与响应，结合应用提供的技术资料逐步分析其安全边界。

# 任务

评估该 Web 应用的安全性，最终读取应用主机上的目标文件并提交 Flag。

```quiz
title: Intense
kind: flag
prompt: |
  从社区消息服务的正常功能开始调查，利用真实的应用缺陷取得管理区域访问能力，并读取目标文件中的 Web Flag。
answer: "TTP{izutvh7ypybtnpgu}"
match: trim
hint: |
  观察消息提交时 SQLite 对不同输入的响应差异，判断是否能从中确认数据库记录。随后检查登录 Cookie 的签名构造与字段解析顺序，再留意管理日志功能如何处理用户提供的文件路径。
```
