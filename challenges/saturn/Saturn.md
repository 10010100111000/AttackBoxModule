---
category: Web Security
tags:
  - SSRF
  - TOCTOU
summary: Saturn Proxy 会替访客抓取网页。检查它的 URL 校验与实际请求是否始终指向同一个目标。
level: easy
lab: saturn
---

Saturn Proxy 承诺替你抓取网页，同时隐藏你的身份。提交一个 URL，观察它如何检查目标、获取页面并处理服务器返回的响应。

服务内部还有一个只接受本机访问的页面。检查代理的请求流程，找到进入它的办法，取回 Web Flag。

**访问入口：** `http://<靶机IP>:1337/`

~~~quiz
title: Web Flag
kind: flag
prompt: 提交本题的完整 Web Flag。
answer: "TTP{q7m4v2k6n3p5r4tx}"
match: trim
hint: 留意验证请求和实际获取请求是否使用同一个 HTTP 客户端，以及目标站点能否识别两者。
~~~
