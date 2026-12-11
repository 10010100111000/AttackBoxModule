---
category: Web Security
tags:
  - SSTI
summary: 一个邮件通知表单会将提交内容显示在页面上。检查它的服务端处理方式。
level: easy
lab: bike
---

Bike 网站目前仍处于建设阶段。公开页面提供一个邮件通知表单，访客可以留下邮箱，以便在服务上线后收到通知。

请检查这个表单的服务端处理方式，并取得目标服务保存的 Flag。

**访问入口：** http://<靶机IP>:80/

~~~quiz
title: 获取服务端 Flag
kind: flag
prompt: |
  提交从目标 Web 服务中取得的完整 Flag。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
~~~
