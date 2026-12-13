---
category: Web Security
tags:
  - IDOR
summary: Ledger 的财务团队收到反馈：普通卖家可能看到了不属于自己的历史发票。
level: easy
lab: ledger
---

Ledger 为供应商提供发票管理服务。请注册一个普通卖家账户，从日常发票业务入手，检查历史发票的账户归属，并提交财务记录中的 Flag。

**访问方式：** 使用平台分配的靶机 IP，通过 HTTP 访问 TCP/8000。

~~~quiz
title: 财务发票记录
kind: flag
prompt: |
  请提交 Ledger 财务发票记录中保存的完整 Flag。
answer: "TTP{owjzi6bww373wfuq}"
match: trim
hint: |
  从普通卖家可见的发票列表和详情入手，核对发票所属卖家与当前账户是否一致。
~~~
