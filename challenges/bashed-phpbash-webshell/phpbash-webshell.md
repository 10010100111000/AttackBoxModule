---
category: Web Security
tags:
  - Web Shell
summary: 开发团队曾在网站上留下浏览器内使用的维护工具。旧项目已经搬走，这个工具却好像忘了下班。
level: easy
lab: bashed
---

开发团队以前喜欢把各种小工具直接放在服务器上，省得每次都要搭建开发环境。后来项目搬迁了，人员也换了几轮，网站倒是一直没人动过。

新来的运维人员看到那个熟悉的开发目录时，愣了一下：“这个东西……现在还有人在用吗？”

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
