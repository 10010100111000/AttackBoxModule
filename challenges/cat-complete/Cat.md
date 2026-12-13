---
category: Linux Privilege Escalation
tags:
  - XSS
  - SQLi
  - SSH
  - Credential Reuse
summary: "征集照片只是开始，评委和工作人员还要一起办完这场比赛。"
level: hard
lab: cat
---

# 赛事运营

The Best Cat Competition 正在征集猫咪照片。会员提交作品后，评委会从投稿中选出入围选手。

~~~quiz
title: 比赛网站的服务器文件
kind: flag
prompt: |
  提交比赛网站中 `web.txt` 的完整内容。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
~~~

~~~quiz
title: 员工 Axel 的个人文件
kind: flag
prompt: |
  提交 Axel 主目录中 `user.txt` 的完整内容。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
hint: |
  Axel 是员工的个人账户，区别于运行比赛网站的服务账户。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 `root` 账户主目录中 `root.txt` 的完整内容。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
~~~
