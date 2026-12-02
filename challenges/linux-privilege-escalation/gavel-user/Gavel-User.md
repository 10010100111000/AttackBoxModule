---
summary: Web 执行权限与本地账户复用了同一凭据，但 SSH 明确拒绝该账户。
level: medium
lab: gavel
---

# Gavel — Auctioneer

## 场景

Web Shell 以 www-data 运行。恢复的管理员密码与本地 auctioneer 账户复用，但 SSH 服务通过 DenyUsers 限制该用户直接登录。

## 任务

1. 重复完成 SQL 注入和 Web RCE 阶段。
2. 从 Web 执行上下文切换到本地 auctioneer 用户。
3. 验证 SSH 拒绝策略与本地 su 身份验证的区别。
4. 读取 auctioneer 家目录中的 Flag 03。

```quiz
title: Local User Access (Flag 03)
kind: flag
prompt: |
  完成前两个 Flag 阶段，通过本地 su 身份切换到 auctioneer，并读取 /home/auctioneer/user.txt。
answer: "TTP{gavelcusr2m4p7xy}"
match: trim
hint: |
  凭据复用不代表 SSH 允许该用户登录。检查 sshd_config 中的用户限制。
```
