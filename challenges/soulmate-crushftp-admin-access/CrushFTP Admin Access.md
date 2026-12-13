---
category: Web Security
tags:
  - Authentication Bypass
summary: "会员上传的图片由文件服务统一管理。"
level: medium
lab: soulmate
---

# 文件管理

Soulmate 的成员可以在个人主页上更新资料、更换头像。社区团队负责管理上传的文件和日常维护工作。

访问入口为 `http://<靶机IP>/`。

~~~quiz
title: 文件管理区
kind: flag
prompt: |
  提交文件服务管理区对应的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: 比较普通访问与管理功能的授权条件。
~~~
