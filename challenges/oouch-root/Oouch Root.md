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
title: 获取 SSH 用户目录中的 Flag
kind: flag
prompt: |
  使用获得的正常 SSH 用户访问权限，提交该用户目录中的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~

~~~quiz
title: 获取目标系统最高权限区域的 Flag
kind: flag
prompt: |
  在目标环境中取得最高权限后，提交对应的完整 Flag。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
~~~
