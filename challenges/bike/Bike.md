---
category: Web Security
tags:
  - SSTI
summary: Bike 网站正在筹备上线，访客可以留下邮箱等待开放通知。检查这个简单的登记服务是否做好了上线准备。
level: easy
lab: bike
---

你在网上闲逛时，发现了一个叫 Bike 的网站。

网站还没正式开放，页面上只有一个邮箱登记框，旁边写着：“留下邮箱，我们上线时通知你。”

看起来项目团队正在努力争取第一批用户。你决定帮他们做一次免费的上线前检查——反正他们也没说不可以。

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
