---
summary: 管理员可以修改竞拍规则。规则会被 PHP 动态注册为函数，并在真实出价请求中执行。
level: medium
lab: gavel
---

# Gavel — Auction Rules

## 场景

库存查询泄露了竞拍管理员的凭据。管理面板允许管理员调整竞拍规则，竞拍服务会在处理出价时加载并执行规则代码。

## 任务

1. 使用 Flag 01 阶段发现的凭据进入管理员面板。
2. 检查规则字段如何进入 `runkit_function_add()`。
3. 修改某个拍卖规则，并通过正常的出价请求触发规则执行。
4. 以 Web 服务身份读取 Flag 02。

```quiz
title: Runkit PHP Execution (Flag 02)
kind: flag
prompt: |
  完成 PDO SQL 注入阶段，使用恢复的管理员凭据触发真实 Runkit 规则执行，并以 www-data 身份读取 /opt/gavel/flags/web.txt。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: |
  修改规则本身不会执行代码。需要找到会调用 ruleCheck 的真实竞拍请求。
```
