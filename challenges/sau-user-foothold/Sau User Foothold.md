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

从公开请求收集服务开始，检查服务端请求转发的访问范围，并调查内部监控应用的登录处理方式，取得 puma 用户的 User Flag。

**访问入口：** `http://<靶机IP>:55555/`。

本题从全新靶机实例开始，在取得 puma 的命令执行能力并读取 User Flag 后结束，不要求 SSH 登录或 Root 提权。

~~~quiz
title: 获取 puma 用户的 User Flag
kind: flag
prompt: |
  取得 puma 用户的命令执行权限后，提交其主目录中保存的完整 User Flag。
answer: "TTP{o3st4smc3ylmg5la}"
match: trim
hint: |
  检查 Request Baskets 创建 basket 时的转发目标和响应设置，确认能否读取目标内部的 HTTP 服务。进入 Maltrail 登录页面后，再观察 username 参数在登录失败处理中的行为。
~~~
