---
category: Web Security
tags:
  - IDOR
summary: "财务在复核旧发票时，发现其中有一位并不属于这家商户的客户。"
level: easy
lab: ledger
---

# 发票归档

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
