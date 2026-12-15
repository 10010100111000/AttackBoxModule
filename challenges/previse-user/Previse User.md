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
~~~
