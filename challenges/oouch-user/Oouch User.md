---
category: Linux Fundamentals
tags:
  - CSRF
  - OAuth
  - SSH
summary: "成员在不同服务中使用的身份，怎样对应到同一个人？"
level: hard
lab: oouch
---

# 成员账户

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
title: 最终提交 · 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~
