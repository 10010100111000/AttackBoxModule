---
category: Web Security
tags:
  - Web Shell
summary: 开发团队曾在网站上留下浏览器内使用的维护工具。旧项目已经搬走，这个工具却好像忘了下班。
level: easy
lab: bashed
---

**现场记录**

网站首页看起来很普通。继续翻找时，却发现开发团队似乎给自己留了一扇方便的“后门”——当然，他们大概不会这么称呼它。

更有意思的是，这个开发团队早就不在这里办公了。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: Developer Console
kind: flag
prompt: |
  找到并使用网站遗留的开发工具，取得 Web 服务账户的命令执行能力，并提交完整 User Flag。
answer: "TTP{wwbukzq7xisxgmmf}"
match: trim
hint: |
  除了首页直接展示的内容，也留意开发团队曾经公开介绍或使用过的资源。
~~~
