---
summary: 分析手表商城的商品详情查询，调查服务端如何从数据库读取产品记录。
level: medium
lab: zipping
---

# 场景

Zipping Watches 的商品详情页会根据请求中的产品编号展示商品信息。普通商品查询看起来工作正常，但商城还保存着一些不会直接展示在目录页中的内部记录。

# 任务

从正常商品查询开始，分析服务端的数据访问行为，取得内部记录中的 Broken Query 标记并提交 Flag 02。

```quiz
title: Broken Query
kind: flag
prompt: |
  调查商品详情查询与数据库响应，找到内部记录中的标记并提交。
answer: "TTP{qp2azynnoy42yge4}"
match: trim
hint: 比较正常与异常输入的响应，留意服务端过滤规则与查询结果结构。
```
