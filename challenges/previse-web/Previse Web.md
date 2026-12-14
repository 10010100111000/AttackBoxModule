---
category: Web Security
tags:
  - Authentication Bypass
  - Information Disclosure
  - Command Injection
summary: "Previse 是一个内部文件托管门户。请从公开入口开始，检查账户管理、文件归档和日志处理业务。"
level: easy
lab: previse
---

# Previse Web

Previse 为内部用户提供文件托管与访问记录服务。维护团队希望确认账户管理、文件归档和日志处理流程是否正确限制了用户权限。

请从公开服务入口开始，完成一次 Web 安全审查。除了正常浏览页面，也要注意服务器对请求的实际响应，以及业务数据在不同处理环节中的流转。

**访问入口：** `http://<靶机IP>:80/`。从公开文件托管门户开始，不需要先进行端口扫描。

~~~quiz
title: HTTP response status
kind: question
prompt: |
  访问未认证的账户管理页面时，服务器返回的 HTTP 状态码是什么？
answer: "302"
match: trim
hint: |
  直接检查未认证账户页面的原始 HTTP 响应状态行；不要让浏览器自动跟随重定向后再判断。
~~~

~~~quiz
title: Account review reference
kind: flag
prompt: |
  提交账户管理页面原始响应中保存的完整 Flag。
answer: "TTP{previse_http_302_7m4q9p2c}"
match: trim
~~~

~~~quiz
title: Redirect destination header
kind: question
prompt: |
  在该账户管理页面的 302 响应中，哪个响应头字段指向登录页面？
answer: "Location"
match: ignore-case
hint: |
  查看同一个 302 响应的响应头，找到用于指示客户端下一步访问地址的字段。
~~~

~~~quiz
title: Backup archive review
kind: flag
prompt: |
  提交站点备份归档中保存的完整 Flag。
answer: "TTP{previse_backup_4v8n2d6r}"
match: trim
~~~

~~~quiz
title: Backup configuration file
kind: question
prompt: |
  备份中用于配置数据库连接的 PHP 文件叫什么？
answer: "config.php"
match: ignore-case
hint: |
  下载并解压站点备份，检查其中的 PHP 配置文件；重点寻找数据库连接配置。
~~~

~~~quiz
title: Web 服务执行身份
kind: question
prompt: |
  通过日志导出功能执行系统命令时，命令实际以哪个 Linux 用户身份运行？
answer: "www-data"
match: ignore-case
hint: |
  从日志导出功能触发无副作用的身份查询，依据实际命令输出确认执行账户；不要根据发行版默认配置猜测。
~~~

~~~quiz
title: PHP command execution function
kind: question
prompt: |
  该站点在 PHP 中使用哪个函数启动外部命令？
answer: "exec()"
match: ignore-case
hint: |
  查看备份中的日志处理 PHP 源码，沿着 delim 参数找到启动外部日志处理程序的 PHP 调用。
~~~

~~~quiz
title: Web processing service reference
kind: flag
prompt: |
  提交 Web 处理服务身份可读取的内部记录中保存的完整 Flag。
answer: "TTP{previse_www_data_9k3p5x7b}"
match: trim
~~~
