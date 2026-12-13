---
category: Web Security
tags:
  - IDOR
summary: "商户平时只接触自己的客户和商品，运营团队还要维护全站商户名录。"
level: medium
lab: ledger
---

# 商户名录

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
title: 发票中的商品资料
kind: flag
prompt: |
  请核对发票明细中的商品资料，提交其中的完整 Flag。
answer: "TTP{n3g2xa4mc45o7ajl}"
match: trim
~~~

~~~quiz
title: 最终提交 · 商户名录
kind: flag
prompt: |
  提交内部商户档案里保存的完整 Flag。
answer: "TTP{4htncgwk6ipujbdv}"
match: trim
~~~
