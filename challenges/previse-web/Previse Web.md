---
category: Web Security
tags:
  - Authentication Bypass
  - Information Disclosure
  - Command Injection
summary: "Previse 的内部文件托管门户即将接受安全审查，维护团队希望确认内部资料的访问边界。"
level: easy
lab: previse
---

Previse 为内部用户提供文件托管服务。维护团队委托你评估门户的安全性，确认受保护的业务资料是否可能遭到未授权访问。

访问入口：`http://<靶机IP>/`（无需 hosts 映射）。

~~~quiz
title: HTTP 临时重定向状态码
kind: question
prompt: |
  访问账户管理页面时，服务器返回的 HTTP 状态码是什么？
answer: "302"
match: trim
~~~

~~~quiz
title: 账户管理响应记录
kind: flag
prompt: |
  提交账户管理页面原始响应中保存的完整 Flag。
answer: "TTP{previse_http_302_7m4q9p2c}"
match: trim
hint: |
  先直接检查账户管理页面的 HTTP 响应。注意状态码、Location 响应头，以及重定向响应是否仍包含页面正文。
~~~

~~~quiz
title: 重定向目标响应头
kind: question
prompt: |
  HTTP 响应中用于指定重定向目标的头部字段是什么？
answer: "Location"
match: ignore-case
~~~

~~~quiz
title: 站点备份归档记录
kind: flag
prompt: |
  提交站点备份归档中保存的完整 Flag。
answer: "TTP{previse_backup_4v8n2d6r}"
match: trim
hint: |
  先从账户管理流程获得站点访问权限，再检查 Files 页面提供的站点归档。解压后留意部署说明和数据库连接配置。
~~~

~~~quiz
title: 数据库连接配置文件
kind: question
prompt: |
  备份中用于配置数据库连接的 PHP 文件叫什么？
answer: "config.php"
match: ignore-case
~~~

~~~quiz
title: Web 命令执行身份
kind: question
prompt: |
  该站点触发外部命令时，命令实际以哪个 Web 服务账户身份运行？
answer: "www-data"
match: ignore-case
~~~

~~~quiz
title: PHP 外部命令执行函数
kind: question
prompt: |
  该站点在 PHP 中使用哪个函数启动外部命令？
answer: "exec()"
match: ignore-case
~~~

~~~quiz
title: Web 处理服务内部记录
kind: flag
prompt: |
  提交 Web 处理服务身份可读取的内部记录中保存的完整 Flag。
answer: "TTP{previse_www_data_9k3p5x7b}"
match: trim
hint: |
  检查日志导出功能如何处理 delim 参数，并确认外部命令实际以哪个 Web 服务身份执行。再检查该身份可读取的私有记录。
~~~
