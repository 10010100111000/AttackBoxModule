---
category: Web Security
tags:
  - Authentication Bypass
  - File Upload
summary: BASE 门户准备开放文件管理服务。受邀检查上线前的账户访问与文件处理流程，确认公开业务是否存在安全问题。
level: easy
lab: base
---

BASE 企业门户提供业务信息和文件管理功能。网站团队正准备扩大文件服务的使用范围，希望在正式开放前确认访客账户与文件处理流程是否安全。

你受邀对公开门户进行一次评估。请完成本题的 Web 安全目标，并提交对应 Flag。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 登录凭据比较函数
kind: question
prompt: |
  登录处理程序使用哪个 PHP 函数比较用户名和密码？
answer: "strcmp"
hint: |
  查看登录页面相关文件，留意程序如何比较用户提交的凭据。
match: trim
~~~

~~~quiz
title: 编辑器遗留文件
kind: question
prompt: |
  登录目录中暴露的 Vim 交换文件使用什么扩展名？
answer: ".swp"
hint: |
  留意登录目录中除正常页面文件以外的编辑器遗留文件。
match: trim
~~~

~~~quiz
title: 参数类型不匹配时的返回值
kind: question
prompt: |
  在靶机使用的 PHP 7.2 中，strcmp() 收到数组参数而不是字符串时返回什么值？
answer: "NULL"
hint: |
  结合 PHP 版本，确认参数类型不符合函数要求时的处理结果。
match: trim
~~~

~~~quiz
title: 文件上传保存位置
kind: question
prompt: |
  文件上传处理程序将上传内容保存到哪个 Web 路径？
answer: "/_uploaded/"
hint: |
  留意上传处理程序如何构造文件保存位置。
match: trim
~~~

~~~quiz
title: Web 服务运行账户
kind: question
prompt: |
  通过上传的 PHP 文件执行命令时，命令实际以哪个系统账户运行？
answer: "www-data"
hint: |
  通过实际执行结果确认命令的有效身份，不要仅根据页面显示的用户名判断。
match: trim
~~~

~~~quiz
title: 获取 Web 阶段 Flag
kind: flag
prompt: |
  完成 Web 初始访问后，提交本题对应的完整 User Flag。
answer: "TTP{hnssssicuympcbde}"
match: trim
hint: |
  获得 Web 服务端执行能力后，检查当前身份能够读取的用户资料。
~~~
