---
category: Web Security
tags:
  - SQLi
summary: "购物车里的商品到了结算页，明细还一致吗？"
level: medium
lab: shared
---

# 订单结算

Shared 是一家日用品网店。顾客把商品加入购物车后，可以到结算页核对品名、数量和价格，再提交订单。

请在 `hosts` 中将 `shared.trytopwn.test` 指向靶机 IP，然后打开 `https://shared.trytopwn.test/`。

~~~quiz
title: 订单结算
kind: flag
prompt: |
  提交结算数据中保存的完整 Flag。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~
