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

请以普通会员身份注册并提交一份作品。检查投稿资料如何进入评委的审核流程，以及审核操作如何处理会员提交的内容。最终取得比赛网站服务器保存的 `web.txt` 文件，并提交文件中的完整内容。

**访问入口：** `http://<靶机IP>:80/`。直接访问目标 IP 即可，无需 hosts 映射。

~~~quiz
title: 评委审核页面使用的会员字段
kind: question
prompt: |
  哪个注册字段会作为会员身份显示在评委查看的投稿页面中？
answer: "username"
match: trim
hint: |
  对比注册账户时提交的身份信息与评委打开投稿详情后显示的内容。
~~~

~~~quiz
title: 投稿接受处理入口
kind: question
prompt: |
  管理员接受猫咪投稿时，浏览器向哪个 PHP 文件发送 POST 请求？
answer: "accept_cat.php"
match: trim
hint: |
  在评委页面观察 Accept 操作触发的网络请求，确认服务端接收请求的文件。
~~~

~~~quiz
title: 比赛网站的服务器 Flag
kind: flag
prompt: |
  请提交从比赛网站服务器取得的 `web.txt` 文件中的完整内容。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
hint: |
  普通会员提交作品后，关注评委浏览器如何查看投稿，以及接受操作如何处理投稿名称。
~~~
