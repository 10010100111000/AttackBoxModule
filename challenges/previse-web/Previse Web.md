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

**访问入口：** `http://<靶机IP>/`（HTTP/80）。不需要额外的 hosts 映射。

~~~quiz
title: HTTP response status
kind: question
prompt: |
  HTTP 响应使用哪个状态码表示临时重定向？
answer: "302"
match: trim
~~~

~~~quiz
title: Account review reference
kind: flag
prompt: |
  提交账户管理页面原始响应中保存的完整 Flag。
answer: "TTP{previse_http_302_7m4q9p2c}"
match: trim
hint: |
  先直接检查账户管理页面的 HTTP 响应。注意状态码、Location 响应头，以及重定向响应是否仍包含页面正文。
~~~

~~~quiz
title: Redirect destination header
kind: question
prompt: |
  HTTP 响应中用于指定重定向目标的头部字段是什么？
answer: "Location"
match: ignore-case
~~~

~~~quiz
title: Backup archive review
kind: flag
prompt: |
  提交站点备份归档中保存的完整 Flag。
answer: "TTP{previse_backup_4v8n2d6r}"
match: trim
hint: |
  先从账户管理流程获得站点访问权限，再检查 Files 页面提供的站点归档。解压后留意部署说明和数据库连接配置。
~~~

~~~quiz
title: Backup configuration file
kind: question
prompt: |
  备份中用于配置数据库连接的 PHP 文件叫什么？
answer: "config.php"
match: ignore-case
~~~

~~~quiz
title: Web service identity
kind: question
prompt: |
  在 Ubuntu Apache 默认配置中，Web 工作进程通常以哪个低权限服务账户运行？
answer: "www-data"
match: ignore-case
~~~

~~~quiz
title: PHP command execution function
kind: question
prompt: |
  该站点在 PHP 中使用哪个函数启动外部命令？
answer: "exec()"
match: ignore-case
~~~

~~~quiz
title: Web processing service reference
kind: flag
prompt: |
  提交 Web 处理服务身份可读取的内部记录中保存的完整 Flag。
answer: "TTP{previse_www_data_9k3p5x7b}"
match: trim
hint: |
  检查日志导出功能如何处理 delim 参数，并确认外部命令实际以哪个 Web 服务身份执行。再检查该身份可读取的私有记录。
~~~
