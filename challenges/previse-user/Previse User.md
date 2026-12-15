---
category: Linux Fundamentals
tags:
  - SSH
  - Password Cracking
  - Credential Reuse
summary: "Previse 的 Web 审查已经完成。现在需要确认站点账户与主机身份之间是否存在不安全的信任关系。"
level: easy
lab: previse
---

# Previse User

Previse 的文件门户和日志服务已经完成初步审查。请继续检查应用保存的账户信息，以及这些身份在主机服务中的使用方式。

本题从全新靶机的公开 HTTP 入口开始。请重新完成所需的 Web 调查，再继续验证账户信息与 SSH 身份；不依赖其他 Challenge 的完成记录或已有会话。

**访问入口：** `http://<靶机IP>/`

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

~~~quiz
title: Password hash format
kind: question
prompt: |
  本题账户密码使用哪一种 Unix crypt 哈希方案？
answer: "MD5Crypt"
match: ignore-case
~~~

~~~quiz
title: SSH account access
kind: flag
prompt: |
  提交 Previse 主机普通支持账户持有的完整 Flag。
answer: "TTP{previse_user_8x2q5m7k9v3n}"
match: trim
hint: |
  从备份中的数据库配置入手，检查账户表保存的密码摘要；识别哈希格式，离线恢复后验证该凭据是否也用于 SSH。
~~~
