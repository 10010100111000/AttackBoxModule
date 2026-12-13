---
category: Web Security
tags:
  - SQLi
summary: "读者忘了密码，找回账户的第一步是填写邮箱。"
level: hard
lab: usage
---

# 读者账户

Daily Blogs 的读者可以申请找回账户，编辑则在后台维护自己的个人资料和博客内容。

请在 `hosts` 中将 `usage.trytopwn.test` 指向靶机 IP，然后打开 `http://usage.trytopwn.test/`。

```quiz
title: 博客账户记录
kind: flag
prompt: |
  提交博客数据库中账户记录所含的完整 Flag。
answer: "TTP{e5m776ewghhlzoen}"
match: trim
```
