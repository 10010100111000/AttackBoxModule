---
category: Web Security
tags:
  - IDOR
summary: "归档的发票应当只对所属商户可见。"
level: easy
lab: ledger
---

# 发票归档

Ledger 的商户从自己的商品目录里选货、开票，再把开好的发票存入档案。财务人员发现，几张发票上的记录似乎对不上。你在平台上的身份是普通商户。

访问入口为 `http://<靶机IP>:8000/`。

~~~quiz
title: 财务发票
kind: flag
prompt: |
  提交财务发票对应的完整 Flag。
answer: "TTP{owjzi6bww373wfuq}"
match: trim
~~~
