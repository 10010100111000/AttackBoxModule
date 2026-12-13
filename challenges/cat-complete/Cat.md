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
title: 摄影比赛网站的运行账户
kind: flag
prompt: |
  请提交运行摄影比赛网站的服务账户持有的完整 Web Flag。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
~~~

~~~quiz
title: 赛事工作人员的主机账户
kind: flag
prompt: |
  请提交赛事工作人员在服务器上的个人账户持有的完整 User Flag。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
~~~

~~~quiz
title: 比赛服务器的系统管理员
kind: flag
prompt: |
  请提交比赛服务器的系统管理员持有的完整 Root Flag。这里指系统管理权限，区别于网站的作品评审权限。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
~~~
