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
title: 财务发票
kind: flag
prompt: |
  提交财务发票对应的完整 Flag。
answer: "TTP{owjzi6bww373wfuq}"
match: trim
~~~

~~~quiz
title: 库存记录
kind: flag
prompt: |
  提交库存记录对应的完整 Flag。
answer: "TTP{n3g2xa4mc45o7ajl}"
match: trim
~~~

~~~quiz
title: 内部通讯录
kind: flag
prompt: |
  提交内部通讯录对应的完整 Flag。
answer: "TTP{4htncgwk6ipujbdv}"
match: trim
~~~
