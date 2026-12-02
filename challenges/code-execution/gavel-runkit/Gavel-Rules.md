---
summary: 管理员可以修改竞拍规则。规则会被 PHP 动态注册为函数，并在真实出价请求中执行。
level: medium
lab: gavel
---

# Gavel — Auction Rules

## 场景

库存查询泄露了竞拍管理员的凭据。管理面板允许管理员调整竞拍规则，竞拍服务会在处理出价时加载并执行规则代码。

## 任务

1. 从公开 Git 元数据恢复网站源码，找到 PDO 查询中的排序字段注入。
2. 通过 SQL 注入提取 Flag 01 和管理员凭据。
3. 登录管理面板，修改竞拍规则并通过真实出价请求触发 Runkit PHP 执行。
4. 以 Web 服务身份读取 Flag 02。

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
