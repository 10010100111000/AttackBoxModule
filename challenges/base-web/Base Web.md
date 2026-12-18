---
category: Web Security
tags:
  - Authentication Bypass
  - File Upload
summary: BASE 门户准备开放文件管理服务。登录页面和文件上传功能都已上线，网站团队却还没来得及做一次像样的检查。
level: easy
lab: base
---

**上线通知**

BASE 企业门户的文件管理功能现已开放。员工可登录门户上传和管理业务文件。

项目负责人补充了一句：“登录和上传都测试过了，应该没问题。”

嗯……这句话通常值得再确认一下。

**访问入口：** \`http://<靶机IP>:80/\`

请检查门户的登录与文件管理功能，最终取得 Web 服务进程能够读取的 Web Flag。

~~~quiz
title: 编辑器遗留文件
kind: question
prompt: |
  登录目录中暴露的 Vim 交换文件使用什么扩展名？
answer: ".swp"
hint: |
  查看登录目录中的文件列表，留意是否存在与正常 PHP 页面相关的编辑器临时文件。
match: trim
~~~

~~~quiz
title: 登录凭据比较函数
kind: question
prompt: |
  登录处理程序使用哪个 PHP 函数比较用户名和密码？
answer: "strcmp"
hint: |
  读取发现的编辑器临时文件，检查登录处理程序如何比较用户提交的用户名和密码。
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
title: Web 服务账户 Flag
kind: flag
prompt: |
  提交 Web 服务账户能够读取的完整 Web Flag。
answer: "TTP{zjbkiklumz5m5ffs}"
match: trim
hint: |
  获得 Web 服务端执行能力后，检查当前身份能够读取的应用运行资料。
~~~
