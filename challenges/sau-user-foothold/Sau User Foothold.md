---
category: Web Security
tags:
  - SSRF
  - Command Injection
summary: 请求收集服务允许转发到其他地址。请检查它能否访问内部监控应用，以及该应用如何处理登录请求。
level: easy
lab: sau
---

## 场景

运维团队使用 HTTP 请求收集服务检查来自不同系统的回调。近期，内部监控应用出现了异常登录记录。

## 任务

Request Baskets 用于收集并转发 HTTP 请求，内部监控应用则负责处理服务状态与登录操作。检查请求转发配置和内部应用的输入处理方式，最终取得应用运行账户的 Flag。

**访问入口：** `http://<靶机IP>:55555/`。

~~~quiz
title: 获取 puma 用户的 User Flag
kind: flag
prompt: |
  取得 puma 用户的命令执行权限后，提交其主目录中保存的完整 User Flag。
answer: "TTP{o3st4smc3ylmg5la}"
match: trim
hint: |
  检查请求收集服务如何配置转发目标，再对照内部监控应用的登录失败处理，关注用户输入在服务端如何被使用。
~~~
