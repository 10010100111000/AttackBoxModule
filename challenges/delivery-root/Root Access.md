---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
summary: "一张工单背后，还有一套供支持人员使用的工作环境。"
level: medium
lab: delivery
---

# 客服团队的工作环境

客户提交工单后，凭工单信息就能查询进度。Delivery 的支持人员会在团队频道里讨论处理方案，再向客户回复。

~~~quiz
title: 内部频道消息
kind: flag
prompt: |
  提交团队工作区内部频道消息中的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{p3c7n5b2x4k6m7qd}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{r4t6w2j7c5n3q7ps}"
match: trim
~~~
