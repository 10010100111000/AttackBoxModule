---
category: Web Security
tags:
  - IDOR
summary: 卖家可以接触哪些发票、库存和内部通讯录资料？
level: medium
lab: ledger
---

Ledger 的运营人员使用内部通讯录维护卖家资料。请以普通卖家的身份核对可见范围，分别提交发票档案、库存记录和内部通讯录的 Flag。

**访问入口**　目标主机的 HTTP 服务（端口 8000）。

~~~quiz
title: 财务发票档案
kind: flag
prompt: |
  请提交 Ledger 财务发票档案中保存的完整 Flag。
answer: "TTP{owjzi6bww373wfuq}"
match: trim
~~~

~~~quiz
title: 供应商库存记录
kind: flag
prompt: |
  请提交受限库存记录中的完整 Flag，注意区分商品库存记录和发票档案。
answer: "TTP{n3g2xa4mc45o7ajl}"
match: trim
~~~

~~~quiz
title: 运营团队的内部通讯录
kind: flag
prompt: |
  请提交运营人员维护的内部卖家通讯录中保存的完整 Flag。
answer: "TTP{4htncgwk6ipujbdv}"
match: trim
~~~
