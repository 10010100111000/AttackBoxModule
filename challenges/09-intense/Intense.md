---
category: Web Security
tags:
  - Access Control
summary: 社区开放了消息发布功能，管理日志也应该对访客开放吗？
level: hard
lab: intense
---

# 场景

一个社区消息服务允许访客账户登录、发布短消息，并提供应用源码下载。服务还包含一个用于查看应用日志的管理区域。

请从公开页面和正常业务功能开始，检查请求与响应，结合应用提供的技术资料逐步分析其安全边界。

# 任务

评估该 Web 应用的安全性，最终读取应用主机上的目标文件并提交 Flag。

```quiz
title: 社区消息服务的受保护文件
kind: flag
prompt: |
  请提交 Intense 消息服务目标文件中保存的完整 Web Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
```
