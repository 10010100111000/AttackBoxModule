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

Horizontall 的运维团队委托你检查其公开服务。评估范围仅限提供的目标实例。请从公开网站开始，检查页面加载的资源与公开业务接口，并验证管理功能的身份边界。

**访问入口：** `http://<靶机IP>:80/`。从该公开入口开始；从页面 JavaScript 资源发现 API 主机名后，将该主机名映射到同一靶机 IP，再访问管理接口。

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
title: 获取 Horizontall 用户账户的 Flag
kind: flag
prompt: |
  提交本阶段取得的完整用户级 Flag。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
hint: |
  核对公开管理功能暴露的应用配置信息与主机账户之间的关系。
~~~
