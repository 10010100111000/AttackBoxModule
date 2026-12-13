---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - File Upload
  - Credential Reuse
  - Sudo
summary: "BASE 的工作人员如何保管客户交付的文件？"
level: easy
lab: base
---

# 文件服务运维

BASE 的公开网站介绍公司业务。需要交付文件时，工作人员会登录同一站点的文件管理区。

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
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{hnssssicuympcbde}"
match: trim
hint: |
  本题要求主机用户的 Flag，网站登录名不作为提交结果。
~~~

~~~quiz
title: 识别 sudo 授权程序
kind: question
prompt: |
  john 可以通过 sudo 执行哪个程序？
answer: "/usr/bin/find"
hint: |
  请填写程序的完整绝对路径，不含命令行参数。
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{zo3rnievhwviea3c}"
match: trim
~~~
