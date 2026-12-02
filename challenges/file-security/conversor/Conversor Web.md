---
category: Web Security
tags:
  - File Upload
  - File Write
summary: 调查 Nmap XML 转换工具的文件处理流程，理解上传路径与服务器端 XSLT 处理之间的信任边界。
level: intermediate
lab: conversor
---

# Conversor Web

## 场景

一个面向安全测试人员的在线工具可以把 Nmap XML 扫描结果转换成 HTML 报告。注册并登录后，你可以上传扫描文件和样式表。

请从正常业务功能开始，检查文件上传、转换和后台处理之间的关系。

## 任务

调查应用公开的源码与部署信息，利用文件处理流程中的缺陷取得 Web 服务运行账户的执行能力，并提交 Web Flag。

```quiz
title: Web Flag
kind: flag
prompt: |
  在 Conversor 应用中取得 Web 服务运行账户的执行能力，读取并提交 Web Flag。
answer: "TTP{8ed9639b8ffe90ce}"
match: trim
hint: 从 About 页面提供的源码与部署说明入手，留意上传文件名和 XSLT 转换的文件输出行为。
```
