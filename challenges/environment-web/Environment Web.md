---
category: Web Security
tags:
  - Auth Bypass
  - File Upload
summary: 从一个环境保护倡议网站开始，调查其公开页面、会员入口与文件上传功能，找到通往 Web 服务端的真实立足点。
level: medium
lab: environment
---

# 场景

一个环境保护倡议组织开放了公开网站和会员管理入口。近期网站维护人员调整了登录与资料管理功能，你需要从公开页面开始调查，找到进入管理区域的方法，并确认文件上传功能是否存在安全问题。

目标主机使用训练域名 `environment.test`。请先将目标 IP 映射到该域名：

```text
<TARGET_IP> environment.test
```

# 任务

1. 枚举网站公开页面、路由和服务端技术栈。
2. 找到会员登录入口，分析 Laravel 环境配置与登录逻辑。
3. 进入管理区域，检查个人资料中的文件上传功能。
4. 利用真实文件管理组件的上传缺陷获得 PHP 服务端执行能力。
5. 以 `www-data` 身份读取 Web Flag。

```quiz
title: Web Foothold
kind: flag
prompt: |
  完成 Web 入口利用，并通过实际 PHP 执行上下文读取 Web Flag。
answer: "TTP{r7m2k9q4v6x3p5az}"
match: trim
hint: 从公开页面、错误响应和会员资料上传功能逐步调查，不要假设漏洞入口。
```
