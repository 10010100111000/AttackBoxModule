---
category: Web Security
tags:
  - Reflected XSS
  - WonderCMS
  - Admin Browser
  - CVE-2023-41425
summary: 编辑团队会打开读者投稿的链接，请核对投稿与编辑身份之间的访问边界。
level: medium
lab: wondercms-xss
---

Northbound Press 是一个独立出版网站。读者可以浏览文章，并向编辑团队推荐网站。编辑人员使用自己的工作会话查看收到的链接。

请审查公开投稿流程与编辑身份之间的权限边界，取得编辑团队可访问的 Web Flag。

**访问入口：** `http://<靶机 IP>:8080/`（HTTP TCP/8080）。

~~~quiz
title: 获取编辑团队的 Web Flag
kind: flag
prompt: |
  提交编辑团队可访问的完整 Web Flag。
hint: 留意编辑团队如何打开收到的投稿链接，以及登录页面如何处理链接中的页面参数。
answer: "TTP{glisdlnxtrr63pom}"
match: trim
~~~
