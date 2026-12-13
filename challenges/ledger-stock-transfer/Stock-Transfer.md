---
category: Web Security
tags:
  - IDOR
  - Business Logic
summary: "财务正在核对一张发票上的商品。卖家在自己的目录里找不到它。"
level: medium
lab: ledger
---

# 发票明细

商户在 Ledger 里维护客户和商品资料。开票时，商户选定客户，再从商品目录中添加明细。开过的发票可以随时调出来核对。

你使用的是普通商户账户。

访问入口为 `http://<靶机IP>:8000/`。

~~~quiz
title: 归档发票的客户资料
kind: flag
prompt: |
  请核对归档发票上的客户资料，提交其中的完整 Flag。
answer: "TTP{owjzi6bww373wfuq}"
match: trim
~~~

~~~quiz
title: 最终提交 · 发票中的商品资料
kind: flag
prompt: |
  请核对发票明细中的商品资料，提交其中的完整 Flag。
answer: "TTP{n3g2xa4mc45o7ajl}"
match: trim
~~~
