---
category: Linux Fundamentals
tags:
  - CSRF
  - OAuth
  - SSH
summary: 社区门户与独立身份服务共享账户资料。继续调查授权流程，确认外部身份服务究竟向已注册应用开放了哪些账户资源。
level: hard
lab: oouch
---

Oouch 的会员门户依赖独立的身份授权服务。请核对站点管理资料与主机用户资料的访问范围，分别提交两项 Flag。

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: Oouch 主机用户的个人目录
kind: flag
prompt: |
  请提交 Oouch 普通系统用户个人目录中保存的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~
