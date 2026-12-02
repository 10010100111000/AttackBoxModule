---
category: Linux Fundamentals
tags:
  - Credential Access
  - SSH
summary: 从 Web 服务账户的访问能力出发，调查应用数据库中的凭据存储方式并建立 SSH 用户访问。
level: intermediate
lab: conversor
---

# Conversor SSH

## 场景

你已经在 Conversor 主机的 Web 服务账户下取得执行能力。继续调查应用运行环境、数据库和本机服务，寻找能够建立正常用户访问的凭据。

## 任务

识别应用数据库中保存的账户凭据，恢复可用的登录信息，并通过 SSH 建立普通 Linux 用户会话。提交该用户的 User Flag。

```quiz
title: User Flag
kind: flag
prompt: |
  通过应用凭据发现建立 SSH 用户立足点，读取并提交 User Flag。
answer: "TTP{92280af41d90110f}"
match: trim
hint: 检查应用实际使用的数据库、密码哈希算法，以及主机上开放的远程登录服务。
```
