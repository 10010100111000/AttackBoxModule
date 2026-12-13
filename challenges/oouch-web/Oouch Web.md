---
category: Web Security
tags:
  - CSRF
  - OAuth
summary: "一个社区账户可以关联外部身份，谁来确认这次关联？"
level: hard
lab: oouch
---

# 身份关联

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
