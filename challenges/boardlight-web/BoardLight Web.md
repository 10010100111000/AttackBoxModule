---
category: Web Security
tags:
  - PHP Code Injection
summary: BoardLight 对外提供网络安全咨询服务，网站设计得相当专业。至于他们自己的线上系统是否同样可靠，值得打个问号。
level: easy
lab: boardlight
---

BoardLight 是一家网络安全咨询公司，官网上写着他们能帮助客户发现并修复安全问题。

你最近收到一份供应商评估委托。对方希望你先看看这家公司的公开网站，再决定是否把后续项目交给他们。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: CRM 服务账户 Flag
kind: flag
prompt: |
  取得 Web 应用服务账户可读取的完整 Flag。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
hint: |
  先从给出的公开 HTTP 入口检查站点信息与虚拟主机线索。找到业务 CRM 后，检查其网站内容编辑功能如何处理用户提供的页面内容。
~~~
