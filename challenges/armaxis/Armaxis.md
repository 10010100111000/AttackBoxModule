---
category: Web Security
tags:
  - IDOR
  - LFI
  - Command Injection
summary: Armaxis 的军械调度系统新增了账户恢复和武器派发功能。维护人员确信重置邮件只会影响申请人本人，而派发备注也只是普通的格式化文本。
level: easy
lab: armaxis
---

Armaxis 最近上线了一套新的军械调度系统，账户恢复和邮件收件箱也一起投入使用。维护人员对这套流程很有信心，认为每个恢复令牌都有明确归属，而派发备注只负责展示。

主站运行在 TCP 1337，配套收件箱运行在 TCP 8080。检查账户恢复与武器派发流程，找出其中的问题，并提交从派发记录中取得的 Flag。

~~~quiz
title: 武器派发记录
kind: flag
prompt: |
  提交你从武器派发记录中恢复出的完整 Flag。
answer: "TTP{armaxis_web_mailbox_9c41d7e2}"
match: trim
hint: |
  对照重置令牌的归属与实际被修改的账户，再检查管理员备注中的图片 URL 是如何处理的。
~~~
