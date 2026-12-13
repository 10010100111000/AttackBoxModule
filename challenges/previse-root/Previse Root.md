---
category: Linux Privilege Escalation
tags:
  - Sudo
  - PATH Hijacking
summary: "文件共享平台由谁负责日常维护？"
level: easy
lab: previse
---

# 共享服务维护

Previse 供团队成员共享文件。成员登录后可以查看文件列表、上传资料，管理员还可以查看使用记录。

访问入口为 `http://previse.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: "HTTP 响应状态"
kind: question
prompt: |
  HTTP 响应使用哪个状态码表示临时重定向？
answer: "302"
match: trim
~~~

~~~quiz
title: 账户审核记录
kind: flag
prompt: |
  提交账户管理页面原始响应中保存的完整 Flag。
answer: "TTP{previse_http_302_7m4q9p2c}"
match: trim
~~~

~~~quiz
title: "跳转地址字段"
kind: question
prompt: |
  HTTP 响应中用于指定重定向目标的头部字段是什么？
answer: "Location"
match: ignore-case
~~~

~~~quiz
title: 备份归档
kind: flag
prompt: |
  提交站点备份归档中保存的完整 Flag。
answer: "TTP{previse_backup_4v8n2d6r}"
match: trim
~~~

~~~quiz
title: "备份配置文件"
kind: question
prompt: |
  备份中用于配置数据库连接的 PHP 文件叫什么？
answer: "config.php"
match: ignore-case
~~~

~~~quiz
title: "网站服务身份"
kind: question
prompt: |
  在 Ubuntu Apache 默认配置中，Web 工作进程通常以哪个低权限服务账户运行？
answer: "www-data"
match: ignore-case
~~~

~~~quiz
title: "PHP 函数名称"
kind: question
prompt: |
  该站点在 PHP 中使用哪个函数启动外部命令？
answer: "exec()"
match: ignore-case
~~~

~~~quiz
title: 网站处理记录
kind: flag
prompt: |
  提交 Web 处理服务身份可读取的内部记录中保存的完整 Flag。
answer: "TTP{previse_www_data_9k3p5x7b}"
match: trim
~~~

~~~quiz
title: "密码散列格式"
kind: question
prompt: |
  本题账户密码使用哪一种 Unix crypt 哈希方案？
answer: "MD5Crypt"
match: ignore-case
~~~

~~~quiz
title: 主机账户
kind: flag
prompt: |
  提交 Previse 主机普通支持账户持有的完整 Flag。
answer: "TTP{previse_user_8x2q5m7k9v3n}"
match: trim
~~~

~~~quiz
title: "命令搜索环境变量"
kind: question
prompt: |
  Linux Shell 通过哪个环境变量按顺序查找外部命令？
answer: "PATH"
match: ignore-case
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交 Previse 系统最高权限账户持有的完整 Flag。
answer: "TTP{previse_root_4p6r1s8d2h5w}"
match: trim
~~~
