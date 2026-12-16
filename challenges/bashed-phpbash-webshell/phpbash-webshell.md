---
category: Web Security
tags:
  - Web Shell
summary: 开发团队曾在网站上留下浏览器内使用的维护工具。检查公开站点是否意外暴露了内部开发功能。
level: easy
lab: bashed
---

一支开发团队曾在网站上发布过一些项目资料，方便成员交流和测试。最近网站准备交由新的运维团队接手，但交接前还没有人确认旧的开发资源是否已经妥善清理。

你受邀检查这个公开站点，确认访客是否能够接触到不应该对外开放的开发功能。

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
