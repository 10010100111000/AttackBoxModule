---
category: Web Security
tags:
  - IDOR
  - Business Logic
summary: 卖家开具发票时，能否看到其他供应商的库存？
level: medium
lab: ledger
---

Ledger 允许卖家从自有商品目录中选取开票项目。财务人员发现部分发票出现了其他供应商的商品。请检查发票和库存记录的归属，分别提交两项 Flag。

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
