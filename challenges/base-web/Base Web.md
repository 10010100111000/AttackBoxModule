---
category: Web Security
tags:
  - Authentication Bypass
  - File Upload
summary: "公司官网上有一块专供工作人员使用的文件区。"
level: easy
lab: base
---

# 员工文件区

BASE 的公开网站介绍公司业务。需要交付文件时，工作人员会登录同一站点的文件管理区。

网站使用 HTTP，端口为 `80`。

~~~quiz
title: 识别登录比较函数
kind: question
prompt: |
  登录处理程序使用哪个 PHP 函数比较用户名和密码？
answer: "strcmp"
hint: |
  题目问的是函数名。请省略括号、参数和返回值。
match: trim
~~~

~~~quiz
title: 识别上传目录
kind: question
prompt: |
  上传处理程序将文件保存到哪个 Web 路径？
answer: "/_uploaded/"
hint: |
  请按目录路径作答，保留首尾斜杠，不附带主机名。
match: trim
~~~

~~~quiz
title: 验证 Web 执行身份
kind: question
prompt: |
  通过上传的 PHP 文件执行命令时，Web 服务使用哪个系统账户？
answer: "www-data"
hint: |
  区分文件的上传者与运行网站程序的系统账户。
match: trim
~~~

~~~quiz
title: 最终提交 · 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{hnssssicuympcbde}"
match: trim
hint: |
  本题要求主机用户的 Flag，网站登录名不作为提交结果。
~~~
