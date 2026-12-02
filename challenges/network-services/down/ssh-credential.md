---
summary: 调查真实 PSWM 密码库并通过 SSH 取得普通 Linux 用户权限。
level: medium
lab: down
---

# Credential Recovery

## 场景

你已发现目标运行 SSH，并存在其他本地用户的资料。请继续调查目标主机的密码存储方式。

## 任务

恢复本地用户的登录凭据，利用 SSH 登录并提交普通用户阶段的 User Flag。

~~~quiz
title: SSH User Flag
kind: flag
prompt: |
  取得普通 Linux 用户的 SSH 登录权限，从该账户目录中提交 User Flag。
answer: "TTP{6fkqvye4g46znicf}"
match: trim
hint: 调查目标上真实密码管理工具使用的数据文件格式。
~~~
