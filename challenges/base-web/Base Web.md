---
category: Web Security
tags:
  - Authentication Bypass
  - File Upload
summary: 企业门户的文件管理功能仅向登录用户开放。评估公开 Web 应用的访问控制与文件处理边界。
level: easy
lab: base
---

BASE 企业门户提供公开业务页面和一个需要身份验证的文件管理功能。你受邀对网站进行一次外部 Web 安全评估，目前没有有效的应用账户。

从公开网站及其 Web 功能入手，检查登录处理和文件上传流程，取得 Web 服务执行上下文，并完成本题目标。

**访问入口：** `http://<靶机IP>/`

~~~quiz
title: 识别登录比较函数
kind: question
prompt: |
  登录处理程序使用哪个 PHP 函数比较用户名和密码？
answer: "strcmp"
hint: |
  检查登录目录中公开的编辑器备份文件，关注凭据比较逻辑。
match: trim
~~~

~~~quiz
title: 识别编辑器备份文件
kind: question
prompt: |
  暴露的 Vim 交换文件使用什么扩展名？
answer: ".swp"
hint: |
  查看 /login/ 目录中的文件名。
match: trim
~~~

~~~quiz
title: 判断参数类型错误的返回值
kind: question
prompt: |
  在 PHP 7.2 中，strcmp() 收到数组参数而不是字符串时返回什么值？
answer: "NULL"
hint: |
  注意该版本对参数类型不匹配的处理，以及调用方使用的比较运算符。
match: trim
~~~

~~~quiz
title: 识别上传目录
kind: question
prompt: |
  上传处理程序将文件保存到哪个 Web 路径？
answer: "/_uploaded/"
hint: |
  检查 upload.php 中构造目标文件路径的代码。
match: trim
~~~

~~~quiz
title: 验证 Web 执行身份
kind: question
prompt: |
  通过上传的 PHP 文件执行命令时，Web 服务使用哪个系统账户？
answer: "www-data"
hint: |
  使用上传文件执行身份查询命令，并检查 Apache worker 的运行用户。
match: trim
~~~

~~~quiz
title: 获取 Web 阶段 Flag
kind: flag
prompt: |
  通过 Web 应用的安全缺陷取得 Web 服务执行上下文，并读取本题对应的 User Flag。
answer: "ATB{b4s3_u53r_fl4g_f0r_t35t1ng}"
match: trim
hint: |
  取得 Web 执行上下文后，继续检查当前主机上可访问的用户文件。
~~~
