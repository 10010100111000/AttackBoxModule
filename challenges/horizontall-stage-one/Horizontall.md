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

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 评价数据的来源
kind: question
prompt: |
  首页显示的客户评价来自哪个主机？只填主机名，不含协议、端口或路径。
answer: "api-prod.horizontall.test"
match: trim
hint: |
  检查首页加载的 JavaScript 资源，查找获取评价数据的请求地址；注意请求目标主机可能不同于当前页面主机。
~~~

~~~quiz
title: 确认管理端版本
kind: question
prompt: |
  管理初始化接口的 JSON 响应中，表示应用版本的字段值是什么？
answer: "3.0.0-beta.17.4"
match: trim
hint: |
  检查管理初始化接口返回的 JSON 数据，找到表示应用版本的字段；以目标响应为准，不要只看构建文件中的依赖声明。
~~~

完成本阶段评估后，提交取得的用户级 Flag。

~~~quiz
title: 获取 Horizontall 用户账户的 Flag
kind: flag
prompt: |
  提交本阶段取得的完整用户级 Flag。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
~~~
