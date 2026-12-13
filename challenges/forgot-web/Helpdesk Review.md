---
category: Web Security
tags:
  - HTTP
  - Caching
  - Access Control
summary: "Forgot Helpdesk 承担员工账户恢复与内部支持工作。请从公开服务入口开始，完成一次独立的安全审查。"
level: medium
lab: forgot
---

# Helpdesk Review

Forgot Helpdesk 为员工提供账户恢复、问题跟踪和内部支持服务。近期，运维团队正在复核支持门户中的账户隔离与内部记录访问情况。

请从公开的支持中心开始，完成对该服务的安全评估，并提交目标主机 User 阶段的证明。

**访问入口：** `http://forgot.trytopwn.test/`

~~~quiz
title: 支持工程师的个人账户
kind: flag
prompt: |
  请提交 Forgot Helpdesk 支持工程师在主机上的个人账户持有的完整 User Flag。
answer: "TTP{d76xr4m2k3uzddvj}"
match: trim
~~~
