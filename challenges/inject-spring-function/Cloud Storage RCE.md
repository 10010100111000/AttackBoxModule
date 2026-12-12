---
category: Web Security
tags:
  - File Upload
summary: 云端图片分享服务如何保护用户上传的资料？
level: medium
lab: inject
---

Zodd Cloud 允许用户上传图片并分享预览。请评估图片处理服务能访问的资源，提交应用服务账户的 Flag。

```quiz
title: Cloud Storage RCE
kind: flag
prompt: 通过图片查看功能枚举服务端文件，识别真实易受攻击的 Spring Cloud Function 版本，并利用其路由表达式处理缺陷取得代码执行，提交 Web Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 留意上传完成后的查看流程，以及应用提供的信息。
```
