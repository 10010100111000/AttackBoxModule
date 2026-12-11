---
category: Web Security
tags:
  - SSTI
summary: 分析 Bike 网站的邮箱表单及其服务端处理方式。
level: easy
lab: bike
---

Bike 网站目前仍处于建设阶段，首页提供一个邮箱填写表单。

请观察表单的提交结果，分析网站如何处理用户提交的数据，并完成挑战。

**访问入口：** http://<靶机IP>:80/

~~~quiz
title: 模板与数据
kind: question
prompt: |
  正常进行服务端模板渲染时，用户提交的内容应当作为模板源码还是作为数据处理？
answer: 数据
match: trim
~~~

~~~quiz
title: Bike Web 服务端 Flag
kind: flag
prompt: |
  提交从目标 Web 服务中取得的完整 Flag。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
~~~
