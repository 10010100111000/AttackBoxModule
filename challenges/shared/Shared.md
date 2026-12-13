---
category: Linux Privilege Escalation
tags:
  - SQLi
  - Password Cracking
  - Credential Reuse
  - Cron
  - Sandbox Escape
  - SSH
summary: "一笔订单从购物车走到后台，会留下哪些业务记录？"
level: medium
lab: shared
---

# 商城运营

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
title: 定期任务账户
kind: flag
prompt: |
  提交运行定期任务的系统账户的完整 Flag。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
