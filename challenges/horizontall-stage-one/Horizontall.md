---
category: Web Security
tags:
  - Authentication Bypass
  - Command Injection
summary: 一次面向 Horizontall 对外服务的黑盒评估，重点确认管理功能是否正确隔离。
level: easy
lab: horizontall
---

# Horizontall

Horizontall 的运维团队委托你检查其公开服务。评估范围仅限提供的目标实例。请从公开业务入口开始，记录外部可访问的功能，并验证管理功能的身份边界。

完成本阶段评估后，提交取得的用户级 Flag。

~~~quiz
title: 获取 Horizontall 用户账户的 Flag
kind: flag
prompt: |
  提交本阶段要求的 Flag。
  提示：先从公开站点及其加载的资源入手，留意页面与服务端之间的联系。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
~~~
