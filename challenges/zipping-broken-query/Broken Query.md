---
category: Web Security
tags:
  - SQLi
summary: "顾客想从腕表目录中查看一款商品的详细资料。"
level: medium
lab: zipping
---

# 商品详情

Zipping Watches 的顾客可以在商城浏览腕表、查看商品详情。网站另设招聘页，接受应聘者投递的简历。

访问入口为 `http://<靶机IP>:8080/`。

```quiz
title: 商城数据库
kind: flag
prompt: |
  提交商城数据库中受保护记录里的完整 Flag。
answer: "TTP{qp2azynnoy42yge4}"
match: trim
```
