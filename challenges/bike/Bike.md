---
category: Web Security
tags:
  - SSTI
summary: 分析 Bike 网站的邮箱表单及其服务端处理方式。
level: easy
lab: bike
---

Bike 网站仍处于建设阶段，首页提供一个邮箱填写表单。

请观察表单提交后的页面响应，分析网站的安全问题，并完成挑战。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 识别服务端模板引擎
kind: question
prompt: |
  在邮箱字段提交 `{{7*7}}` 后，错误堆栈显示的模板引擎名称是什么？
answer: "Handlebars"
match: ignore-case
hint: |
  检查提交后返回的解析错误堆栈，关注其中的模板解析器模块路径；这里不会像支持算术表达式的模板引擎那样返回 49。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交 Root Flag。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
~~~
