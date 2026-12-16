---
category: Web Security
tags:
  - XXE
summary: Bounty Hunters 邀请研究人员试用新的漏洞报告门户。报告可以提交了，但后台处理流程似乎还没准备好迎接真正的测试。
level: easy
lab: bountyhunter
---

Bounty Hunters 最近开放了漏洞报告试用入口。团队希望研究人员提交真实报告，帮助他们完善新系统。

你拿到一个试用名额。页面看起来还很简陋，不过提交按钮已经可以正常使用了。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  提交本题对应的完整 User Flag。
answer: "TTP{bountyhunter_user_default}"
match: trim
hint: |
  留意报告内容从浏览器提交后，后台是如何读取和处理它的。
~~~
