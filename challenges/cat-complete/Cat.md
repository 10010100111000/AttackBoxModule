---
category: Linux Privilege Escalation
tags:
  - XSS
  - SQLi
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 猫咪投稿平台由员工维护，评委审核和内部项目协作都依赖同一台主机。
level: medium
lab: cat
---

The Best Cat Competition 通过会员投稿征集猫咪作品。参赛者可以注册账户、上传照片并填写资料，评委会在后台查看作品并决定是否接受。比赛团队还使用同一台主机维护员工账户和内部项目。

请从平台提供的目标开始进行完整安全评估，调查投稿审核、员工账户和内部项目审阅流程之间的信任边界，最终取得目标系统的 root 权限。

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

~~~quiz
title: 内部代码托管服务的版本
kind: question
prompt: |
  主机内部运行的 Gitea 服务版本号是什么？
answer: "1.22.0"
match: trim
hint: |
  取得 Axel 的 SSH 访问后，枚举本机监听服务并确认代码托管服务的版本。
~~~

~~~quiz
title: 仓库描述存储型 XSS 的漏洞编号
kind: question
prompt: |
  当前 Gitea 版本的仓库描述存储型 XSS 对应哪个 CVE 编号？
answer: "CVE-2024-6886"
match: trim
hint: |
  根据实际 Gitea 版本，查阅对应的安全公告，并检查员工邮件中提到的内部项目审阅流程。
~~~

~~~quiz
title: root 用户的 Root Flag
kind: flag
prompt: |
  请提交目标系统 root 用户个人目录中 `root.txt` 文件保存的完整内容。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
hint: |
  关注员工邮件中提到的 Employee Management 项目，以及自动审阅账户访问私有仓库时使用的权限和认证信息。
~~~
