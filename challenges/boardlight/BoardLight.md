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

~~~quiz
title: 客户管理系统
kind: flag
prompt: |
  提交运行 CRM 系统的服务账户的完整 Flag。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{nlth7teztkal4ney}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{g5lz4un5hot7pp2y}"
match: trim
~~~
