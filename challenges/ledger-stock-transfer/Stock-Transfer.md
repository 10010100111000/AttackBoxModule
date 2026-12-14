---
category: Web Security
tags:
  - IDOR
  - Business Logic
summary: 供应商使用自有商品目录开具发票，财务团队发现部分发票出现了其他供应商的商品。
level: medium
lab: ledger
---

Ledger 允许卖家从商品目录选择商品并创建发票。财务团队发现，部分发票的商品归属与开票卖家不一致。请从新注册的普通卖家账户开始，独立检查历史发票和开票商品的归属，并提交两项业务记录中的 Flag。

**访问方式：** 使用平台分配的靶机 IP，通过 HTTP 访问 TCP/8000。

~~~quiz
title: 财务发票记录
kind: flag
prompt: |
  请提交 Ledger 财务发票记录中保存的完整 Flag。
answer: "TTP{owjzi6bww373wfuq}"
match: trim
hint: |
  先检查普通卖家能够访问的历史发票记录及其归属信息。
~~~

~~~quiz
title: 供应商库存记录
kind: flag
prompt: |
  请提交 Ledger 发票明细中受限供应商商品记录所包含的完整 Flag。
answer: "TTP{n3g2xa4mc45o7ajl}"
match: trim
hint: |
  使用普通卖家账户走一遍正常开票流程，留意发票所选商品与商品目录所属卖家之间的关系。
~~~
