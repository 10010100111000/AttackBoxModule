---
category: Linux Privilege Escalation
tags:
  - Sudo
  - PATH Hijacking
summary: "Previse 运维团队希望确认内部系统的安全风险是否会影响整台主机。"
level: easy
lab: previse
---

Previse 的内部文件托管系统已纳入本次安全评估。请从给定目标独立开展调查，验证系统最高权限的安全边界。

~~~quiz
title: HTTP 临时重定向状态码
kind: question
prompt: |
  HTTP 响应使用哪个状态码表示临时重定向？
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

~~~quiz
title: 账户密码哈希格式
kind: question
prompt: |
  本题账户密码使用哪一种 Unix crypt 哈希方案？
answer: "MD5Crypt"
match: ignore-case
~~~

~~~quiz
title: 普通主机账户记录
kind: flag
prompt: |
  提交 Previse 主机普通支持账户持有的完整 Flag。
answer: "TTP{previse_user_8x2q5m7k9v3n}"
match: trim
hint: |
  从备份中的数据库配置入手，检查账户表保存的密码摘要；识别哈希格式，离线恢复后验证该凭据是否也用于 SSH。
~~~

~~~quiz
title: 命令搜索环境变量
kind: question
prompt: |
  Linux Shell 通过哪个环境变量按顺序查找外部命令？
answer: "PATH"
match: ignore-case
~~~

~~~quiz
title: Root 权限记录
kind: flag
prompt: |
  提交 Previse 系统最高权限账户持有的完整 Flag。
answer: "TTP{previse_root_4p6r1s8d2h5w}"
match: trim
hint: |
  检查 sudo 允许执行的维护脚本，留意脚本调用的命令是否使用绝对路径，以及执行时是否保留调用者的 PATH。
~~~
