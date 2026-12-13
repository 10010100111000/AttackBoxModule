---
category: Web Security
tags:
  - HTTP Host Header
  - Web Cache Deception
  - Access Control
summary: "一张关于账户恢复的工单正等着管理员审阅。"
level: medium
lab: forgot
---

# 账户恢复工单

员工忘记密码或遇到登录问题时，可以在 Forgot Helpdesk 申请重置密码，也可以提交工单请支持团队处理。

网站使用 HTTP，端口为 `80`。

~~~quiz
title: 最终提交 · 工单的内部审阅记录
kind: flag
prompt: |
  提交管理员在工单内部审阅记录中留下的完整 Flag。
answer: "TTP{q7m4n2v8c5p3x6kd}"
match: trim
hint: |
  客户看到的是工单回复，支持团队另有内部备注。
~~~
