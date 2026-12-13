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

~~~quiz
title: 识别公开评价数据的来源
kind: question
prompt: |
  提交首页加载评价数据时使用的主机名。
answer: "api-prod.horizontall.test"
match: trim
~~~

~~~quiz
title: 确认管理端版本
kind: question
prompt: |
  提交管理初始化信息报告的版本号。
answer: "3.0.0-beta.17.4"
match: trim
~~~

完成本阶段评估后，提交取得的用户级 Flag。

~~~quiz
title: Horizontall 主机用户
kind: flag
prompt: |
  请提交 Horizontall 服务器上普通用户持有的完整 User Flag。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
~~~
