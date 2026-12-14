---
category: Web Security
tags:
  - Virtual Host
  - Auth
  - CMS
  - Code Injection
  - RCE
summary: 一家网络安全公司的宣传网站看起来相当普通；问题可能不在它展示出来的那一面。
level: easy
lab: boardlight
---

# BoardLight Web

BoardLight 负责企业的安全咨询、监测与日常防护。它的官方网站提供服务介绍和咨询渠道。请从这家公司对外开放的 Web 服务入手，调查应用与管理功能之间的安全边界。

**访问入口：** `http://<靶机IP>:80/`。从公开网站开始调查；后续发现的 CRM 虚拟主机需要自行映射到同一靶机 IP，不要提前假定其域名。

目标是获得 CRM 服务账户可访问的 Flag。

~~~quiz
title: 取得 CRM 服务账户的 Flag
kind: flag
prompt: |
  取得 Web 应用服务账户权限后，提交对应的完整 Flag。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
~~~
