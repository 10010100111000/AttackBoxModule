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

本题包含前置 Web 阶段。请按顺序完成前置 Quiz，再提交主机普通账户阶段的 Flag。

**访问入口：** \`http://previse.trytopwn.test/\`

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

~~~quiz
title: Password hash format
kind: question
prompt: |
  本题账户密码使用哪一种 Unix crypt 哈希方案？
answer: "MD5Crypt"
match: ignore-case
hint: |
  检查数据库用户记录中的 password 字段，识别哈希字符串使用的 Unix crypt 格式；注意它不是普通 MD5。
~~~

~~~quiz
title: SSH account access
kind: flag
prompt: |
  提交 Previse 主机普通支持账户持有的完整 Flag。
answer: "TTP{previse_user_8x2q5m7k9v3n}"
match: trim
~~~
