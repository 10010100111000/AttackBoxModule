---
category: Linux Privilege Escalation
tags:
  - Sudo
  - PATH Hijacking
summary: "Previse 的文件门户与主机维护功能存在跨权限边界的信任关系。请从公开入口完成独立审查。"
level: easy
lab: previse
---

# Previse Root

Previse 的运维团队允许普通支持账户执行一项系统维护操作。请从公开 HTTP 入口重新完成必要的 Web 与账户调查，取得普通主机账户后，再检查维护脚本和权限配置是否会意外扩大账户权限。

**访问入口：** `http://<靶机IP>/`

本题从全新靶机开始，不依赖「Previse User」Challenge 的完成记录或预先建立的会话；按顺序提交 Web、User 和 Root 三个阶段的 Flag。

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
