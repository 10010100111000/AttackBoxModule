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
title: 获取 SSH 用户目录中的 Flag
kind: flag
prompt: |
  使用获得的正常 SSH 用户访问权限，提交该用户目录中的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~
