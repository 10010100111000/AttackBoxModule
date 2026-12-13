---
category: Linux Fundamentals
tags:
  - FTP
  - SSH
  - Credential Reuse
summary: "同事在外办公时，需要查阅团队共享的工作资料。"
level: easy
lab: funnel
---

# 远程办公资料

团队把日常工作资料放在文件服务器上，方便同事远程工作时查阅。部分业务记录由内部系统单独保管。

~~~quiz
title: 检查公开资料
kind: question
prompt: |
  公开的文件传输目录中，用于说明新员工账户安全要求的 PDF 文件名是什么？包含扩展名。
answer: "password_policy.pdf"
match: trim
hint: |
  浏览可读取的目录，关注入职邮件提及的附件。
~~~

~~~quiz
title: 数据库产品
kind: question
prompt: |
  业务记录使用哪种关系型数据库管理系统？请填写产品的完整英文名称。
answer: "PostgreSQL"
match: ignore-case
hint: |
  数据库管理系统的名称和团队创建的业务数据库名称不同。
~~~

~~~quiz
title: 确认服务监听范围
kind: question
prompt: |
  本题的数据库服务绑定在哪个 IPv4 地址上？提交完整 IPv4 地址。
answer: "127.0.0.1"
match: trim
hint: |
  查看训练主机上的 TCP 监听套接字，关注数据库端口对应的 Local Address。
~~~

~~~quiz
title: 最终提交 · 业务数据库
kind: flag
prompt: |
  提交内部业务数据库中保存的完整 Flag。
answer: "TTP{4jqp6sz6nw6hi2kk}"
match: trim
hint: |
  数据库名称、表名和记录内容属于不同层级。提交记录中的完整 Flag。
~~~
