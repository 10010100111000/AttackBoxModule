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
title: 确认服务端模板解析
kind: question
prompt: |
  在邮箱字段提交简单算术模板表达式 `{{7*7}}` 后，页面显示的计算结果是什么？
answer: "49"
match: trim
hint: |
  先使用无害的数字表达式确认输入是否被 Handlebars 编译，而不是直接尝试命令执行。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交 Root Flag。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
~~~
