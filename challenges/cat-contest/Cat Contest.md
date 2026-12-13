---
category: Web Security
tags:
  - XSS
  - SQLi
summary: 比赛网站接收会员上传的猫咪作品，评委会在后台查看投稿并决定是否接受。
level: medium
lab: cat
---

The Best Cat Competition 正在举办新一轮猫咪比赛。会员可以注册账户、上传猫咪照片并填写参赛资料；评委会会在后台查看每份投稿，决定接受或拒绝。

请以普通会员身份注册并提交一份作品。沿着投稿、评审和接受处理的业务流程，检查网站如何处理会员提交的资料。最终取得比赛网站服务器保存的 `web.txt` 文件，并提交文件中的完整内容。

**访问方式：** 直接使用平台分配的靶机 IP，通过 HTTP/80 访问，无需配置额外域名或修改 hosts 文件。

~~~quiz
title: 比赛网站的服务器验证文件
kind: flag
prompt: |
  请提交从比赛网站服务器取得的 `web.txt` 文件中的完整内容。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
hint: |
  从自己提交的作品开始，对照会员页面和评委处理后的结果，留意哪些由会员填写的资料会在后续业务中再次使用。
~~~
