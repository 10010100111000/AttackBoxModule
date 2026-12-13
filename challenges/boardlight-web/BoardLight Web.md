---
category: Web Security
tags:
  - Virtual Host
  - Auth
  - CMS
  - Code Injection
  - RCE
summary: "一家安全咨询公司把服务目录和联系表单放在了一起。"
level: easy
lab: boardlight
---

# 客户咨询

BoardLight 在官网介绍安全咨询服务。访客可以浏览服务项目，也可以留下联系方式，等顾问回复。

访问入口为 `http://boardlight.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 客户管理系统
kind: flag
prompt: |
  提交运行客户管理系统的服务账户所对应的完整 Flag。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
hint: |
  客户管理系统中的员工和运行这个系统的服务账户属于不同的身份体系。
~~~
