---
category: Web Security
tags:
  - SQLi
summary: "顾客想从腕表目录中查看一款商品的详细资料。"
level: medium
lab: zipping
---

# 商品详情

Zipping Watches 一边在网上销售腕表，一边为团队招聘新成员。应聘者可以通过招聘页递交简历。

访问入口为 `http://<靶机IP>:8080/`。

```quiz
title: 商品记录
kind: flag
prompt: |
  提交商城数据库中受保护记录保存的完整 Flag。
answer: "TTP{qp2azynnoy42yge4}"
match: trim
```
