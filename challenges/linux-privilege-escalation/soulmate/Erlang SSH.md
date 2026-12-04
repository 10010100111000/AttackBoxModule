---
category: Linux Privilege Escalation
tags:
  - Erlang
  - OTP SSH
  - CVE-2025-32433
  - Local Port Forwarding
  - Pre-authentication RCE
summary: 通过 OpenSSH 立足点访问 loopback Erlang/OTP SSH 服务，利用 CVE-2025-32433 的预认证消息处理缺陷取得 root 执行能力。
level: medium
lab: soulmate
---

# Erlang SSH — CVE-2025-32433

## 场景

你已经取得 ben 的 OpenSSH 会话。主机还运行着一个仅监听本机回环地址的 Erlang/OTP SSH 服务，端口为 TCP/2222。

先识别服务 Banner 和 Erlang SSH 版本。目标使用 Erlang/OTP 27.3.2、SSH application 5.2.9，属于 CVE-2025-32433 的受影响版本。

## 任务

通过 SSH 本地端口转发访问 127.0.0.1:2222。利用 CVE-2025-32433 在认证前处理 SSH connection protocol message 的缺陷，取得 root 命令执行能力并读取 Root Flag。

此阶段不需要使用 ben 密码登录 Erlang SSH 服务；ben 凭据的作用是建立到目标 loopback 服务的 SSH 隧道。已认证的 Erlang Shell 是另一条可观察到的替代路径。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  从 ben 的 OpenSSH 会话转发 loopback TCP/2222，利用 CVE-2025-32433 取得 root 执行能力并提交 Root Flag。
answer: "TTP{5nvwfhwqc2yebnnu}"
match: trim
hint: 检查 Erlang SSH Banner、OTP SSH 版本以及认证前可处理的 SSH channel request；不要把 Erlang SSH 当作 OpenSSH。
~~~
