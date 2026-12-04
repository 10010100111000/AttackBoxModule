---
category: Linux Privilege Escalation
tags:
  - Erlang
  - SSH
  - CVE-2025-32433
  - Root
summary: 审计只监听本机回环地址的 Erlang SSH 服务，判断其运行身份、认证配置与 OTP SSH 协议处理边界。
level: medium
lab: soulmate
---

# Erlang SSH Root

## 场景

你已经取得 ben 的 SSH 会话。系统还在 loopback 地址上运行一套独立的 Erlang SSH 服务。它不是 OpenSSH，连接后提供的是 Erlang Shell。

检查监听地址、服务运行身份、OTP 版本以及 SSH daemon 的认证和 shell 配置。比较该版本与 CVE-2025-32433 的影响范围。

## 任务

利用 Erlang SSH 服务的真实权限边界取得 root 执行能力，并读取 Root Flag。

\`\`\`quiz
title: Root Flag
kind: flag
prompt: |
  通过本机 Erlang SSH 服务取得 root 权限，读取并提交 Root Flag。
answer: "TTP{5nvwfhwqc2yebnnu}"
match: trim
hint: 关注 SSH 服务绑定地址、服务进程的 UID，以及登录后实际获得的 shell 类型。
\`\`\`
