---
category: Web Security
tags:
  - Business Logic
summary: "没有注册账户的客户，如何跟进自己的请求？"
level: medium
lab: delivery
---

# 工单身份

Delivery 的客户不必注册就能提交工单，凭工单信息便可查询进度。支持人员在团队工作区里讨论处理方案。

访问入口为 `http://delivery.trytopwn.test/`。请在本机 `hosts` 文件中将以下域名映射到靶机 IP。

`delivery.trytopwn.test`、`helpdesk.delivery.trytopwn.test`

~~~quiz
title: 团队工作区
kind: flag
prompt: |
  提交 Delivery 内部团队消息中保存的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~
