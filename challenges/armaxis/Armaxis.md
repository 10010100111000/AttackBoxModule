---
category: Web Security
tags:
  - IDOR
  - LFI
  - Command Injection
summary: Armaxis 的军械调度台负责账户恢复与装备派发。近期出现的异常邮件和派发记录，让维护人员开始怀疑这套流程并不像看起来那么可靠。
level: easy
lab: armaxis
---

Armaxis 的外勤部门使用调度台管理账户与装备派发。最近，几份账户恢复邮件和派发记录引起了维护人员注意，但他们始终没能定位问题。

主站监听 TCP 1337，配套收件箱监听 TCP 8080。检查这套系统，找出问题，并从派发记录中取得 Flag。

~~~quiz
title: 武器派发记录
kind: flag
prompt: |
  提交你从武器派发记录中恢复出的完整 Flag。
answer: "TTP{armaxis_web_mailbox_9c41d7e2}"
match: trim
hint: |
  留意重置令牌与目标账户之间的关系，再观察派发备注中的图片内容是如何生成的。
~~~
