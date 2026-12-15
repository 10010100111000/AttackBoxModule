---
category: Web Security
tags:
  - LFI
  - Spring Cloud Function
  - RCE
summary: 从云存储站点的图片上传与查看功能入手，利用文件读取识别后端依赖并取得代码执行。
level: medium
lab: inject
---

# 场景

Zodd Cloud 提供图片上传和云端分享服务。站点看起来功能简单，但图片上传后的查看方式可能暴露服务端文件系统与应用实现细节。

# 任务

从正常的图片上传和查看流程开始，调查文件读取行为，识别应用使用的框架及其依赖版本。根据真实依赖的安全公告，进一步利用应用的路由处理功能取得代码执行，并提交 Web Flag。

**访问入口：** http://靶机IP:8080/

本题只考察 Web 初始访问，不要求 SSH 凭据复用、切换 Linux 用户或 Root 提权。

```quiz
title: Cloud Storage RCE
kind: flag
prompt: 通过图片查看功能枚举服务端文件，识别真实易受攻击的 Spring Cloud Function 版本，并利用其路由表达式处理缺陷取得代码执行，提交 Web Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 先比较上传前后的页面和图片查看链接，关注查看请求中的文件名参数。利用文件读取查看应用构建配置，确认依赖坐标与精确版本；再查阅该版本对应的官方安全公告，并观察应用是否暴露相关路由功能。
```
