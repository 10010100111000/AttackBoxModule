---
category: Web Security
tags:
  - SQLi
summary: 商品详情页根据商品编号展示信息。检查查询结果是否始终处于预期范围。
level: medium
lab: zipping
---

Zipping Watches 的商品详情页会根据请求中的商品编号展示商品信息。商城还保存着一些不会直接展示在公开目录中的业务记录。

请从正常商品详情开始，评估应用如何处理查询条件，以及它是否会返回当前商品之外的数据。

**访问入口：** http://<TARGET_IP>:8080/

```quiz
title: Broken Query
kind: flag
prompt: |
  提交商城数据库中受保护记录保存的完整 Flag。
hint: |
  先确认普通商品编号能够正常查询，再比较包含换行的输入如何影响过滤器的匹配结果；留意响应是否出现公开目录之外的业务记录。
answer: "TTP{qp2azynnoy42yge4}"
match: trim
```
