---
category: Web Security
tags:
  - XSS
  - NoSQLi
  - CORS
  - Command Injection
summary: "Mailroom 的客户咨询需要经过内部团队审核，近期有员工服务出现异常访问记录。"
level: hard
lab: mailroom
---

Mailroom 通过公开网站接收客户咨询，并由内部团队负责后续处理。请检查公开服务及其关联的员工应用，评估外部访客是否能够越过现有访问边界。

入口：`http://mailroom.ttp/`。请先将该主机名解析到当前靶机地址。

~~~quiz
title: 员工认证处理文件
kind: question
prompt: |
  在 Mailroom 的员工应用源码中，负责登录和二次验证令牌处理的 PHP 文件名是什么？
answer: "auth.php"
match: ignore-case
~~~

~~~quiz
title: 客户咨询审核记录
kind: flag
prompt: |
  提交从 Mailroom 客户咨询审核流程中取得的完整 Flag。
answer: "TTP{mailroom_web_review_7c2e9a41}"
match: trim
hint: |
  留意员工审核页面读取客户咨询时，应用服务账户能够访问的业务数据。
~~~
