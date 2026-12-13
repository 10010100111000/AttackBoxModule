---
category: Web Security
tags:
  - IDOR
summary: 检查发票档案是否按公司隔离。
level: easy
lab: ledger
---

Ledger 的卖家可以查阅自己的发票。财务团队接到反馈，有些历史记录可能对其他公司可见。请核对发票归属，提交财务记录中的 Flag。

**访问入口**　目标主机的 HTTP 服务（端口 8000）。

~~~quiz
title: 财务发票档案
kind: flag
prompt: |
  请提交 Ledger 财务发票档案中保存的完整 Flag。
answer: "TTP{owjzi6bww373wfuq}"
match: trim
~~~
