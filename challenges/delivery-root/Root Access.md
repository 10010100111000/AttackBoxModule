---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
summary: "一张工单背后，还有一套供支持人员使用的工作环境。"
level: medium
lab: delivery
---

# 支持系统运维

Delivery 的客户不必注册就能提交工单，凭工单信息便可查询进度。支持人员在团队工作区里讨论处理方案。

访问入口为 `http://delivery.trytopwn.test/`。请在本机 `hosts` 文件中将以下域名映射到靶机 IP。

`delivery.trytopwn.test`、`helpdesk.delivery.trytopwn.test`

~~~quiz
title: 团队工作区
kind: flag
prompt: |
  提交团队工作区中的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{p3c7n5b2x4k6m7qd}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交目标 Linux 管理员主目录中的完整 Flag。
answer: "TTP{r4t6w2j7c5n3q7ps}"
match: trim
~~~
