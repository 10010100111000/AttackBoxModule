---
category: Linux Privilege Escalation
tags:
  - CSRF
  - OAuth
  - SSH
  - Command Injection
summary: Oouch 需要核对会员、站点管理员与主机管理员的权限。
level: hard
lab: oouch
---

Oouch 的会员门户与授权服务共用一套运行环境。请核对业务管理和主机维护的权限分工，分别提交管理员资料区、普通主机用户和系统管理员的 Flag。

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

~~~quiz
title: Oouch 服务器管理员
kind: flag
prompt: |
  请提交 Oouch 主机系统管理员持有的完整 Flag。这里的管理员负责整台主机。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
~~~
