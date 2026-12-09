---
category: Web Security
tags:
  - VHost Enumeration
  - CMS
  - Authentication Bypass
  - Command Injection
summary: 一家公司的静态网站可能隐藏着未公开的内容管理 API。请从公开页面开始调查。
level: easy
lab: horizontall
---

# Horizontall API and User

你接手了一次针对 Horizontall 网站的安全评估。公开首页看起来只是一个普通的企业介绍页面，没有明显的交互入口。

**起点：** 靶机 HTTP 服务。先将 `horizontall.test` 指向靶机地址；不要预先添加其他虚拟主机。

检查公开站点的前端资源，识别它实际依赖的后台服务。评估该服务的版本、身份验证与管理功能，并利用真实漏洞取得应用服务账户的执行权限。

取得应用服务账户可读取的 User Flag。

~~~quiz
title: 取得应用服务账户的 Flag
kind: flag
prompt: |
  取得 Strapi 应用服务账户的执行权限，并提交该账户可读取的完整 User Flag。
answer: "TTP{replace-with-generated-release-flag}"
match: trim
~~~
