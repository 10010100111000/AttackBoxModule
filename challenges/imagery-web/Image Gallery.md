---
category: Web Security
tags:
  - XSS
summary: 图片工作区的审核团队会打开用户提交的问题报告。
level: medium
lab: imagery
---

Image Gallery 为用户提供图片上传、整理与问题反馈功能。近期，审核团队收到了一批需要进一步检查的报告。请从公开的图片管理服务开始，完成对审核流程的安全评估。

**访问入口：** http://靶机IP:8000/

提交管理员审阅流程中保存的完整 Flag。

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
