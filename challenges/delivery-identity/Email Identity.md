---
category: Web Security
tags:
  - Business Logic
summary: "没有注册账户的客户，如何跟进自己的请求？"
level: medium
lab: delivery
---

# 工单身份

客户提交工单后，凭工单信息就能查询进度。Delivery 的支持人员会在团队频道里讨论处理方案，再向客户回复。

访问入口为 `http://delivery.trytopwn.test/`。请在本机 `hosts` 文件中将以下域名映射到靶机 IP。

`delivery.trytopwn.test`、`helpdesk.delivery.trytopwn.test`

~~~quiz
title: 内部频道消息
kind: flag
prompt: |
  提交团队工作区内部频道消息中的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~
