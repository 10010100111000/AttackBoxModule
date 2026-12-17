---
category: Linux Privilege Escalation
tags:
  - XSS
  - SQLi
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 猫咪投稿平台由比赛团队运营，会员投稿与评委审核构成主要业务流程。
level: medium
lab: cat
---

The Best Cat Competition 是一个面向会员的猫咪作品征集平台。会员可以注册账户、上传照片并填写参赛资料，评委会在后台查看投稿并决定是否接受。

请从平台提供的目标开始，自行发现可访问的攻击面并完成安全评估，最终取得目标系统的最高权限。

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
  请提交从比赛网站服务器取得的完整 Flag。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
hint: |
  检查会员身份信息在评委详情页中的呈现方式，以及接受投稿时服务端如何处理投稿名称。
~~~

~~~quiz
title: 用户密码摘要算法
kind: question
prompt: |
  会员注册流程使用哪种摘要算法保存账户密码？
answer: "MD5"
match: trim
hint: |
  检查应用数据库中的用户记录，并结合注册流程确认密码摘要的格式。
~~~

~~~quiz
~~~quiz
title: 主机普通用户的 User Flag
kind: flag
prompt: |
  请提交通过本题取得的普通用户权限下可读取的完整 Flag。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
hint: |
  检查系统中与员工登录活动相关的记录，判断其中的信息是否能够用于验证普通用户身份。
~~~

~~~quiz
~~~quiz
~~~quiz
title: root 用户的 Root Flag
kind: flag
prompt: |
  请提交目标系统最高权限下取得的完整 Flag。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
hint: |
  关注主机上的内部业务资源与自动化流程，检查不同身份之间的访问边界。
~~~
