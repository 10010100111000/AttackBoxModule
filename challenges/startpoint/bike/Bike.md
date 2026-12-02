---
category: Web Security
tags:
  - Web Application
summary: 自行车还没上路，这个尚未开放的预约站点却已藏着服务器的秘密。
level: easy
lab: bike
---

Bike 是一家尚未正式上线的自行车租赁服务。公开网站目前只提供简单的订阅表单，访客可以留下联系邮箱，等待后续通知。

**访问方式：** 启动靶机后，在浏览器打开 `http://<靶机IP>/`（HTTP 80）。本题仅考察该 Web 服务，不需要 SSH 登录或 Linux 提权。

~~~quiz
title: 获取 Bike 网站服务器中的 Flag
kind: flag
prompt: |
  检查 Bike 网站的公开功能，取得服务器端的 Flag 并提交完整内容。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
~~~
