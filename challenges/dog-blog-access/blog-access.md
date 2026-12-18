---
category: Web Security
tags:
  - Information Disclosure
  - Credential Reuse
  - File Upload
summary: 通过真实网站的部署信息和身份验证流程获取 Web 服务权限。
level: easy
lab: dog
---

# Blog Access

## 场景

Dog Blog 是一个正常运营的小型内容管理网站。请从公开网站入口调查其部署信息与管理功能，取得 Web 服务账户可读取的 Flag。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  获取 Web 服务执行权限，提交 Web Flag。
answer: "TTP{giem5zadfcb5gg7a}"
match: trim
hint: 站点开发资料中可能保存了与登录相关的信息。
~~~
