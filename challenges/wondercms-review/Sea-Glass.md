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

请审查公开投稿流程与编辑身份之间的权限边界，取得编辑团队可访问的 Web Flag。本题考察网站阶段。

**访问入口：** `http://<靶机 IP>:8080/`（HTTP TCP/8080）。

~~~quiz
title: 获取编辑团队的 Web Flag
kind: flag
prompt: |
  提交编辑团队可访问的完整 Web Flag。
hint: 观察投稿信息如何在访客和编辑之间流转。编辑团队会在已登录的 CMS 浏览器中查看提交的页面，留意 URL 参数如何影响登录页面的 HTML 属性。
answer: "TTP{glisdlnxtrr63pom}"
match: trim
~~~
