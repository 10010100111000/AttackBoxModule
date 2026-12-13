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

访问入口为 `http://<靶机IP>/`。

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

~~~quiz
title: 最终提交 · 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户的 Flag 文件内容。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
~~~
