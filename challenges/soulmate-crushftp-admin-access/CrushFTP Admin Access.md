---
category: Web Security
tags:
  - Authentication Bypass
summary: "会员上传的图片由文件服务统一管理。"
level: medium
lab: soulmate
---

# 会员图片管理

Soulmate 的成员可以在个人主页上更新资料、更换头像。社区团队负责管理上传的文件和日常维护工作。

网站使用 HTTP，端口为 `80`。

~~~quiz
title: 文件服务管理区
kind: flag
prompt: |
  提交文件管理后台中的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: 比较普通访问与管理功能的授权条件。
~~~
