---
category: Web Security
tags:
  - XSS
  - NoSQLi
  - CSRF
  - Command Injection
summary: "Mailroom 的客户咨询需要经过内部团队审核，近期有员工服务出现异常访问记录。"
level: hard
lab: mailroom
---

Mailroom 通过公开网站接收客户咨询，并由内部团队负责后续处理。请检查公开服务及其关联的员工应用，评估外部访客是否能够越过现有访问边界。

入口：`http://mailroom.trytopwn.test/`。请先将该主机名解析到当前靶机地址。

~~~quiz
title: 员工认证处理文件
kind: question
prompt: |
  在 Mailroom 的员工应用源码中，负责登录和二次验证令牌处理的 PHP 文件名是什么？
answer: "auth.php"
match: ignore-case
~~~

~~~quiz
title: Matthew 的主机记录
kind: flag
prompt: |
  提交 Matthew 主目录中 user.txt 保存的完整 Flag。
answer: "TTP{mailroom_user_matthew_8f3a1c2d}"
match: trim
hint: |
  留意公开咨询在内部审核流程中的呈现方式，并结合员工应用的认证处理逻辑进行检查。
~~~
