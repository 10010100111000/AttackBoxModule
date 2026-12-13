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

~~~quiz
title: 登录跳转的状态码
kind: question
prompt: |
  站点返回的 HTTP 响应中，`Found` 对应哪个三位数状态码？
answer: "302"
match: trim
hint: |
  多个状态码都可以表示重定向。请以响应中的英文状态说明为准。
~~~

~~~quiz
title: 账户审核记录
kind: flag
prompt: |
  提交账户管理页面原始响应中的完整 Flag。
answer: "TTP{previse_http_302_7m4q9p2c}"
match: trim
~~~

~~~quiz
title: 跳转目标
kind: question
prompt: |
  重定向响应中，哪个 HTTP 字段指定浏览器接下来要访问的地址？
answer: "Location"
match: ignore-case
hint: |
  请填写字段名，不要提交跳转后的网址。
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
title: 备份中的配置文件
kind: question
prompt: |
  备份中保存数据库连接配置的 PHP 文件叫什么？请包含扩展名。
answer: "config.php"
match: trim
hint: |
  题目只要求文件名，不需要目录或文件内容。
~~~

~~~quiz
title: 网站处理记录
kind: flag
prompt: |
  提交网站处理服务可读取的内部记录中的完整 Flag。
answer: "TTP{previse_www_data_9k3p5x7b}"
match: trim
~~~

~~~quiz
title: 支持人员账户
kind: flag
prompt: |
  提交 Previse 主机上支持人员普通账户的完整 Flag。
answer: "TTP{previse_user_8x2q5m7k9v3n}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{previse_root_4p6r1s8d2h5w}"
match: trim
~~~
