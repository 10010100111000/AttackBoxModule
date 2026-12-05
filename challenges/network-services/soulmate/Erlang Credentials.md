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

检查服务进程、启动参数、脚本权限和认证配置。启动脚本中包含 ben 的认证配置，Credential Flag 也嵌入在同一份 Erlang 服务配置中。

## 任务

从实际 Erlang SSH 配置中发现 ben 的凭据，并从 TTP_CREDENTIAL_FLAG 配置注释中读取 Credential Flag。

~~~quiz
title: Credential Flag
kind: flag
prompt: |
  审计 Erlang SSH 服务启动脚本，找到 ben 的认证配置和 TTP_CREDENTIAL_FLAG 标记，提交 Credential Flag。
answer: "TTP{elxwzxrwwkvpafjq}"
match: trim
hint: 不要只检查 Web 应用目录；留意 root 启动的 escript、user_passwords 选项及其相邻的配置标记。
~~~
