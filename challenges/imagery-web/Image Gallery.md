---
category: Web Security
tags:
  - XSS
summary: "上传一张照片，看看在线相册能做哪些调整。"
level: medium
lab: imagery
---

# 图片处理

Image Gallery 为每位用户提供个人相册。上传照片后，用户可以在线调整图片，再把处理好的版本保存下来。

访问入口为 `http://<靶机IP>:8000/`。

~~~quiz
title: 管理员审阅记录
kind: flag
prompt: |
  提交管理员审阅记录中的完整 Flag。
answer: "TTP{c5e4z3nfgwi6oa2y}"
match: trim
~~~
