---
summary: 一个竞拍网站将排序字段拼接进 PDO 查询。通过源码和响应差异，调查参数化查询中未被参数化的 SQL 结构。
level: medium
lab: gavel
---

# Gavel — Sort Order

## 场景

Gavel Auction 提供账户注册、竞拍和库存页面。站点的 Git 元数据可以公开访问，开发人员将库存排序字段拼接到 SQL 查询中。

## 任务

1. 找到并恢复网站源码，确认库存查询如何处理 `sort` 和 `user_id`。
2. 观察 PDO 占位符与反引号标识符的处理方式，读取数据库中的竞拍账户记录。
3. 找到 `challenge_secrets` 中的审计记录，并通过 SQL 注入提取 Flag 01。

```quiz
title: Inventory SQL Injection (Flag 01)
kind: flag
prompt: |
  通过库存排序参数中的 PDO SQL 注入，从数据库 challenge_secrets 表中提取 inventory_audit 对应的 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  重点关注 sort 被放进反引号标识符后，PDO 如何处理查询模板中的问号。不要把普通 user_id 参数当作唯一占位符。
```
