---
category: Web Security
tags:
  - CSRF
  - OAuth
summary: "成员想用另一个身份登录，同时保留原来的社区账户。"
level: hard
lab: oouch
---

# 身份关联

Oouch 是一个社区网站。成员可以给已有账户关联外部身份，也可以通过站内表单给管理员留言。

访问入口为 `http://<靶机IP>:5000/`。

~~~quiz
title: 社区管理员资料
kind: flag
prompt: |
  提交社区管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
hint: |
  提交社区资料区中的 Flag。管理员的显示名称并非提交内容。
~~~
