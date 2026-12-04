---
category: Linux Fundamentals
tags:
  - OpenSSH
  - Credential Reuse
  - Linux User
summary: 使用从 Erlang 服务配置中发现的凭据验证跨服务密码复用，并建立普通 Linux 用户会话。
level: easy
lab: soulmate
---

# Soulmate SSH Foothold

## 场景

你已经发现 Erlang SSH 服务使用的 ben 凭据。主机还运行着标准 OpenSSH 服务。

验证该凭据是否被其他服务账户复用，并确认登录后的真实身份与权限范围。

## 任务

通过 OpenSSH 登录为 ben，读取并提交 User Flag。

\`\`\`quiz
title: User Flag
kind: flag
prompt: |
  使用发现的凭据建立 ben 的 SSH 会话，读取并提交 User Flag。
answer: "TTP{bajia2thwfgp473x}"
match: trim
hint: 使用标准 SSH 服务验证凭据复用，并检查 ben 的主目录与权限。
\`\`\`
