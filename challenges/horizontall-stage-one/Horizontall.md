---
category: Web Security
tags:
  - Authentication Bypass
  - Command Injection
summary: "Horizontall 在官网展示项目案例，还刊登了客户的评价。"
level: easy
lab: horizontall
---

# 网站账户

Horizontall 在官网展示团队提供的数字服务和客户评价。访客可以浏览项目介绍，联系团队洽谈合作。

网站使用 HTTP，端口为 `80`。

~~~quiz
title: 评价数据的来源
kind: question
prompt: |
  首页显示的客户评价来自哪个主机？只填主机名，不含协议、端口或路径。
answer: "api-prod.horizontall.test"
match: trim
hint: |
  页面本身和页面显示的数据可能来自不同来源。
~~~

~~~quiz
title: 最终提交 · 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
~~~
