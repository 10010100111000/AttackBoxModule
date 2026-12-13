---
category: Linux Privilege Escalation
tags:
  - Cron
  - SSH
summary: "订单提交后，团队还需要整理商城的业务数据。"
level: medium
lab: shared
---

# 业务分析

Shared 是一家日用品网店。顾客把商品加入购物车后，可以到结算页核对品名、数量和价格，再提交订单。

~~~quiz
title: 订单结算
kind: flag
prompt: |
  提交结算数据中保存的完整 Flag。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~

~~~quiz
title: 最终提交 · 定期任务账户
kind: flag
prompt: |
  提交运行定期任务的系统账户的完整 Flag。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~
