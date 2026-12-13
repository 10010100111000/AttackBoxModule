---
category: Web Security
tags:
  - IDOR
summary: "运营人员维护的商户名录，普通卖家能看到多少？"
level: medium
lab: ledger
---

# 商户名录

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

~~~quiz
title: 库存调拨
kind: flag
prompt: |
  提交库存调拨对应的完整 Flag。
answer: "TTP{n3g2xa4mc45o7ajl}"
match: trim
~~~

~~~quiz
title: 最终提交 · 内部商户名录
kind: flag
prompt: |
  提交内部商户名录对应的完整 Flag。
answer: "TTP{4htncgwk6ipujbdv}"
match: trim
~~~
