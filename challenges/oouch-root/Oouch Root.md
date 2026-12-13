---
category: Linux Privilege Escalation
tags:
  - CSRF
  - OAuth
  - SSH
  - Command Injection
summary: "社区的登录和留言功能背后，谁在维护这些服务？"
level: hard
lab: oouch
---

# 社区系统维护

Oouch 的成员可以用本站账户登录，也可以关联外部身份。遇到账户问题时，成员可以给社区管理员留言。

访问入口为 `http://<靶机IP>:5000/`。

~~~quiz
title: 管理员资料区
kind: flag
prompt: |
  提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
~~~
