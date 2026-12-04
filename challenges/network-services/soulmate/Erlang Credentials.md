---
category: Linux Fundamentals
tags:
  - Erlang
  - Credential Discovery
  - Password Reuse
summary: 从 Web 服务账户的文件读取能力出发，审计 Erlang SSH 服务配置并识别跨服务凭据复用。
level: intermediate
lab: soulmate
---

# Erlang Credentials

## 场景

你已经取得 Web 服务账户下的命令执行能力。主机还运行着一个本地 Erlang SSH 服务，其启动脚本和配置由系统服务管理。

检查服务进程、启动参数、脚本权限和认证配置，判断它使用了哪些账户凭据。

## 任务

从实际 Erlang SSH 配置中发现凭据，并读取该阶段的 Credential Flag。

\`\`\`quiz
title: Credential Flag
kind: flag
prompt: |
  审计 Erlang SSH 服务配置，找到并提交 Credential Flag。
answer: "TTP{elxwzxrwwkvpafjq}"
match: trim
hint: 不要只检查 Web 应用目录；留意系统服务启动脚本、运行用户与 SSH 配置选项。
\`\`\`
