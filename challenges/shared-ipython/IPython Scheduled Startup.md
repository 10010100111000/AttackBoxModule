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

访问入口为 `https://shared.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 结算记录
kind: flag
prompt: |
  提交结算记录中的完整 Flag。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~

~~~quiz
title: 最终提交 · 定期任务账户
kind: flag
prompt: |
  提交定期任务账户持有的完整 Flag。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~
