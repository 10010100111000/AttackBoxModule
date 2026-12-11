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
title: Bike 服务端 Flag
kind: flag
prompt: |
  提交从目标服务中取得的完整 Flag。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
~~~
