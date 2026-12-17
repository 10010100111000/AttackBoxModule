---
category: Web Security
tags:
  - XSS
summary: 图片工作区的审核团队会打开用户提交的问题报告。
level: medium
lab: imagery
---

Image Gallery 提供图片上传、整理和问题反馈功能。审核团队会查看用户提交的问题报告。请检查报告提交与后台审核流程中的访问边界，取得管理员审阅记录中的 Flag。

**访问入口：** `http://<靶机 IP>:8000/`

~~~quiz
title: 取得管理员审阅记录中的 Flag
kind: flag
prompt: |
  找到管理员审阅记录所包含的完整 Flag，并提交答案。
answer: "TTP{c5e4z3nfgwi6oa2y}"
match: trim
hint: |
  观察问题反馈提交后的处理流程：报告由谁查看？审核页面如何处理报告正文？留意浏览器会话与管理员专属页面之间的权限边界。
~~~
