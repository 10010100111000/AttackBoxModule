---
category: Linux Privilege Escalation
tags:
  - XSS
  - SQLi
  - SSH
summary: 猫咪摄影大赛的评委和维护人员分别能访问哪些资料？
level: hard
lab: cat
---

The Best Cat Competition 开放了作品投稿和评审。评委负责审核照片，员工维护网站，系统管理员负责主机。

请评估三类职责的权限划分，分别提交 Web、User 和 Root Flag。

~~~quiz
title: Cat — Web Flag
kind: flag
prompt: |
  完成公开网站的管理员审核与 Web 服务端利用，提交 Web Flag。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
~~~

~~~quiz
title: Cat — User Flag
kind: flag
prompt: |
  继续调查数据库凭据与 Apache 日志，取得员工 SSH 访问权限并提交 User Flag。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
~~~

~~~quiz
title: Cat — Root Flag
kind: flag
prompt: |
  完成内部 Gitea 项目审阅链，取得 root 权限并提交 Root Flag。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
~~~
