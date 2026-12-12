---
category: Linux Privilege Escalation
tags:
  - Sudo
  - PATH Hijacking
summary: Previse 的备份工作由值班人员执行，系统管理权限是否仍受限制？
level: easy
lab: previse
---

Previse 通过文件门户处理账户资料和备份档案。值班人员需要维护服务，但不负责所有系统管理工作。

请按下方五个目标，分别提交账户资料、备份档案、应用服务、普通用户和系统管理员的 Flag。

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

~~~quiz
title: Command search environment variable
kind: question
prompt: |
  Linux Shell 通过哪个环境变量按顺序查找外部命令？
answer: "PATH"
match: ignore-case
~~~

~~~quiz
title: System administrator access
kind: flag
prompt: |
  提交 Previse 系统最高权限账户持有的完整 Flag。
answer: "TTP{previse_root_4p6r1s8d2h5w}"
match: trim
~~~
