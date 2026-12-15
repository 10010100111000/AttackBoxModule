---
category: Web Security
tags:
  - SSRF
  - Command Injection
summary: 一项看似普通的请求收集服务，可能触及不该由外部访问的内部业务。
level: easy
lab: sau
---

## 场景

运维团队使用 HTTP 请求收集服务检查来自不同系统的回调。近期，内部监控应用出现了异常登录记录。

## 任务

从公开服务开始检查，确认应用之间的访问边界，并取得目标 Linux 服务账户持有的用户级 Flag。

**访问入口：** `http://<靶机IP>:55555/`

~~~quiz
title: 获取监控服务运行账户的 Flag
kind: flag
prompt: |
  提交监控服务运行账户持有的完整 Flag。
hint: |
  先检查请求收集服务能否访问主机本地的其他应用，再观察内部监控服务如何处理登录请求。
answer: "TTP{o3st4smc3ylmg5la}"
match: trim
~~~
