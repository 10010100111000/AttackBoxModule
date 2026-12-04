---
category: Linux Privilege Escalation
tags:
  - Erlang
  - SSH
  - Service Misconfiguration
  - Root
summary: 审计仅监听本机回环地址的 Erlang SSH 服务，识别其真实运行身份、认证配置和权限边界。
level: medium
lab: soulmate
---

# Erlang SSH Root

## 场景

你已经取得 ben 的 SSH 会话。系统还运行着一套独立的 Erlang SSH 服务。它不是 OpenSSH，连接后提供的是 Erlang Shell。

检查监听地址、服务进程、启动脚本、运行用户以及 Shell 的实际执行身份。不要假设不同 SSH 服务共享相同的权限模型。

## 任务

沿着目标实际存在的 Erlang/SSH 权限边界取得 root 执行能力，并读取 Root Flag。

\`\`\`quiz
title: Root Flag
kind: flag
prompt: |
  调查目标的 Erlang SSH 服务及其实际权限边界，取得 root 权限并提交 Root Flag。
answer: "TTP{5nvwfhwqc2yebnnu}"
match: trim
hint: 先确认服务进程由哪个系统账户启动，再验证登录后获得的 Shell 身份。
\`\`\`
