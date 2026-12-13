---
category: Linux Privilege Escalation
tags:
  - SSTI
  - Insecure Deserialization
  - SSH
  - GPG
summary: "社区成员在前台互动，平台团队在后台维护服务。"
level: medium
lab: hacknet
---

# 社区运维

HackNet 的成员可以发布动态、浏览其他人的主页，也可以给感兴趣的帖子点赞。

~~~quiz
title: 社区成员资料
kind: flag
prompt: |
  提交社区成员账户记录中的完整 Flag。
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: |
  区分成员自己填写的资料和其他人在社区里看到的公开信息。
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: |
  社区成员的昵称与 Linux 登录名不一定相同。
~~~

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交运行 HackNet 网站的服务账户的完整 Flag。
answer: "TTP{bd5arylrndjvuvj2}"
match: trim
hint: |
  网站服务账户代表正在运行的程序，和登录社区的成员身份不同。
~~~

~~~quiz
title: 历史消息
kind: flag
prompt: |
  提交社区历史消息备份中的完整 Flag。
answer: "TTP{aoj3hggcpgi4p5r6}"
match: trim
hint: |
  历史备份保留的是归档时的消息，当前会话列表可能已经改变。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{r5n2k7v4m6q3xapb}"
match: trim
hint: |
  这里要求的是主机的 root Flag，社区管理员的身份只适用于网站。
~~~
