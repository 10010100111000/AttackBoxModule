---
category: Web Security
tags:
  - SSTI
summary: Bike 网站正在筹备上线，访客可以留下邮箱等待开放通知。检查这个简单的登记服务是否做好了上线准备。
level: easy
lab: bike
---

Bike 网站还没有正式开放，项目团队正在收集感兴趣的访客邮箱，以便在网站开放时发送通知。

你偶然发现了这个尚未完工的网站。项目团队似乎对目前的服务很有信心，还在首页放上了一个大大的邮箱登记表。看来，他们对自己的开发成果相当满意。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交本题对应的完整 Root Flag。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
hint: |
  留意访客提交的邮箱地址在网站响应中如何呈现，以及服务端如何生成返回页面。
~~~
