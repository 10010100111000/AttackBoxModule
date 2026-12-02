---
summary: Web 执行权限与本地账户复用了同一凭据，但 SSH 明确拒绝该账户。
level: medium
lab: gavel
---

# Gavel — Auctioneer

## 场景

Web Shell 以 www-data 运行。恢复的管理员密码与本地 auctioneer 账户复用，但 SSH 服务通过 DenyUsers 限制该用户直接登录。

## 任务

1. 从公开 Git 元数据恢复网站源码，利用 PDO SQL 注入提取 Flag 01。
2. 使用恢复的凭据进入管理面板，利用 Runkit 规则执行取得 Flag 02。
3. 从 Web 执行上下文切换到本地 auctioneer 用户。
4. 验证 SSH 拒绝策略与本地 su 身份验证的区别，并读取 Flag 03。

```quiz
title: Inventory SQL Injection (Flag 01)
kind: flag
prompt: |
  从库存排序参数的 PDO SQL 注入中提取 challenge_secrets 表内 inventory_audit 对应的 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  关注 sort 被放进反引号标识符后，PDO 如何处理查询模板中的问号。
```

```quiz
title: Runkit PHP Execution (Flag 02)
kind: flag
prompt: |
  使用 Flag 01 阶段恢复的管理员凭据触发真实 Runkit 规则执行，并以 www-data 身份读取 /opt/gavel/flags/web.txt。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: |
  修改规则本身不会执行代码。需要找到会调用 ruleCheck 的真实竞拍请求。
```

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
