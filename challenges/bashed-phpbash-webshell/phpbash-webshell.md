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

**访问入口：** `http://<靶机IP>:80/`。

本题在取得 Web 服务账户 `www-data` 的命令执行能力并读取对应 Flag 后结束，不要求取得 arrexel 的交互式主机账户、SSH 会话或 Root 权限。

~~~quiz
title: Web 服务账户 Flag
kind: flag
prompt: |
  找到并使用网站遗留的开发工具，取得 Web 服务账户的命令执行能力，并提交该账户能够读取的完整 User Flag。
answer: "TTP{wwbukzq7xisxgmmf}"
match: trim
hint: |
  阅读公开的开发项目说明，留意项目在服务器上的实际部署位置。进入浏览器命令界面后，确认命令执行身份及其可读取的文件。
~~~
