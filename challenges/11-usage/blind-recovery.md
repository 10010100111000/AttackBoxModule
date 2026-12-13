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

访问入口为 `http://usage.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

```quiz
title: 账户数据库
kind: flag
prompt: |
  提交账户记录中保存的完整数据库 Flag。
answer: "TTP{e5m776ewghhlzoen}"
match: trim
```
