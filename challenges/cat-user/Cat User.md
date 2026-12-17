---
category: Linux Fundamentals
tags:
  - XSS
  - SQLi
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 比赛网站的后台业务与主机账户之间存在信任边界。请从公开业务开始，取得目标主机上的普通用户访问权限。
level: medium
lab: cat
---

The Best Cat Competition 是一个猫咪作品征集平台。比赛团队负责维护平台及相关业务资料。请从平台提供的目标开始，独立完成必要调查与利用，最终取得目标主机上的普通用户访问权限。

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
title: 比赛网站的访问标记
kind: flag
prompt: |
  请提交从比赛网站服务器取得的完整 Flag。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
hint: |
  完成会员投稿与评委审核流程后，检查接受操作对数据库和服务器文件的影响。
~~~

~~~quiz
title: 系统日志的读取权限组
kind: question
prompt: |
  哪个 Linux 用户组的成员可以读取系统日志文件？
answer: "adm"
match: trim
hint: |
  取得普通用户访问后，检查账户的附加组，并确认这些组对系统日志的访问权限。
~~~

~~~quiz
title: 主机普通用户的访问标记
kind: flag
prompt: |
  请提交通过本题取得的普通用户权限下可读取的完整 Flag。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
hint: |
  检查系统日志中与员工登录活动相关的记录，确认其中是否包含可用于验证普通用户身份的信息。
~~~
