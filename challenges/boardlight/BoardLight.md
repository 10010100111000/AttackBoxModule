---
category: Linux Privilege Escalation
tags:
  - Virtual Host
  - CMS
  - Code Injection
  - Credential Reuse
  - SSH
  - SUID
  - Linux Privesc
summary: "顾问在前台接收客户咨询，后台还有谁在维护网站？"
level: easy
lab: boardlight
---

# 公司站点运维

BoardLight 在官网介绍安全咨询服务。访客可以浏览服务项目，也可以留下联系方式，等顾问回复。

访问入口为 `http://boardlight.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: CRM 服务账户
kind: flag
prompt: |
  提交CRM 服务账户持有的完整 Flag。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
~~~

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{nlth7teztkal4ney}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{g5lz4un5hot7pp2y}"
match: trim
~~~
