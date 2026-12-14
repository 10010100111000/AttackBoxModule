---
summary: 调查真实 PSWM 密码库并通过 SSH 取得普通 Linux 用户权限。
level: medium
lab: down
---

# Credential Recovery

网络监控服务提供 URL 检查和 TCP 诊断功能。请从靶机初始状态开始，自行侦察公开服务并识别应用入口，沿着实际 Web 功能调查主机上的本地资料与账户凭据，确认目标使用的密码存储方式。题面不预先提供 SSH 服务信息、账户凭据或已有 Web Shell。

~~~quiz
title: SSH User Flag
kind: flag
prompt: |
  取得普通 Linux 用户的 SSH 登录权限，从该账户目录中提交 User Flag。
answer: "TTP{6fkqvye4g46znicf}"
match: trim
hint: 调查目标上真实密码管理工具使用的数据文件格式。
~~~
