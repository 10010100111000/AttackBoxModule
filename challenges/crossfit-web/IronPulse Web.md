---
category: Web Security
tags:
  - XSS
  - CORS
  - CSRF
summary: 俱乐部的公开服务会把异常请求交给内部团队复核。请从会员与留言业务开始，确认这套流程实际信任了哪些访问者。
level: insane
lab: crossfit
---

IronPulse Performance Club 正在整理会员网站的安全问题。公开页面提供课程、教练、活动日志和联系表单；网站团队表示，异常请求会进入内部复核流程。

请从公开业务入口开始，调查网站与其配套服务之间的信任关系，并取得网站服务账户持有的 Flag。

**初始入口：** http://gym.trytopwn.test/

如实验环境未自动解析该域名，请将它映射到靶机 IP。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交通过 IronPulse 网站业务流程取得的完整 Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
match: trim
~~~
