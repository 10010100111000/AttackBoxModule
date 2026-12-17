---
category: Web Security
tags:
  - IDOR
  - Broken Access Control
summary: Ledger 运营团队维护卖家资料目录，普通卖家是否能访问不属于自己的内部记录？
level: medium
lab: ledger
---

Ledger 为供应商提供发票和商品管理服务，运营团队另有卖家资料目录。请从新注册的普通卖家账户开始，独立检查历史发票、开票商品和运营资料三个业务区域的访问边界，并提交相应的三项 Flag。

**访问入口：** `http://<靶机 IP>:8000/`

~~~quiz
title: 财务发票记录
kind: flag
prompt: |
  请提交 Ledger 财务发票记录中保存的完整 Flag。
answer: "TTP{owjzi6bww373wfuq}"
match: trim
hint: |
  从普通卖家可见的发票列表和详情入手，核对历史记录的账户归属。
~~~

~~~quiz
title: 供应商库存记录
kind: flag
prompt: |
  请提交 Ledger 发票明细中受限供应商商品记录所包含的完整 Flag。
answer: "TTP{n3g2xa4mc45o7ajl}"
match: trim
hint: |
  观察正常开票流程中商品的选择与发票明细，留意商品资料所属方与当前卖家的关系。
~~~

~~~quiz
title: 运营团队的卖家目录
kind: flag
prompt: |
  请提交 Ledger 运营团队卖家资料目录中保存的完整 Flag。
answer: "TTP{4htncgwk6ipujbdv}"
match: trim
hint: |
  留意普通卖家与运营管理人员在资料查询和维护方面的职责差异。
~~~
