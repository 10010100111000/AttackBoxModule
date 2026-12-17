---
category: Linux Fundamentals
tags:
  - XSS
  - SQLi
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 比赛网站的评委流程与员工账户共享主机数据。请从公开业务开始，取得运维人员的 Linux 用户访问权限。
level: medium
lab: cat
---

The Best Cat Competition 的员工负责审核会员投稿、维护比赛数据库和检查服务器日志。请从平台提供的目标开始，调查投稿审核流程与员工账户之间的信任边界，最终取得主机普通用户 Axel 的访问权限。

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
  完成会员投稿与评委审核流程后，检查接受操作对数据库和服务器文件的影响。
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
title: Rosa 账户所属的日志读取组
kind: question
prompt: |
  哪个 Linux 用户组允许 Rosa 读取系统日志文件？
answer: "adm"
match: trim
hint: |
  取得 Rosa 的账户访问后，检查她所属的附加组，以及这些组对日志目录的访问权限。
~~~

~~~quiz
title: 员工 Axel 的 User Flag
kind: flag
prompt: |
  请提交主机用户 Axel 个人目录中 `user.txt` 文件保存的完整内容。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
hint: |
  检查 Rosa 可读取的 Apache 访问日志，留意员工登录请求是否记录了认证信息；再验证发现的凭据能否用于 SSH。
~~~
