---
category: Linux Fundamentals
tags:
  - FTP
  - SSH
  - Credential Reuse
summary: "运维团队同时维护文件传输、远程接入和内部数据服务，外部访问是否会影响核心业务资料？"
level: easy
lab: funnel
---

某运维团队为日常工作提供文件传输与远程接入服务。请调查对外服务的访问范围，核对它们与内部业务资料之间的权限边界，取得数据库阶段的 Flag。

~~~quiz
title: 识别文件传输服务
kind: question
prompt: |
  文件传输服务建立控制连接后返回的欢迎文本是什么？不包含三位 FTP 状态码。
answer: "Funnel FTP Server"
match: trim
hint: |
  观察服务建立连接时返回的第一条响应，而不是目录内容。
~~~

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
title: 确认登录账户
kind: question
prompt: |
  成功登录本题 SSH 服务后，当前 Linux 账户名是什么？
answer: "christine"
match: trim
hint: |
  公开资料中的收件人不等于成功认证的用户，登录后检查当前身份。
~~~

~~~quiz
title: 识别数据库服务
kind: question
prompt: |
  内部关系型数据库服务使用什么数据库管理系统？提交标准英文名称。
answer: "PostgreSQL"
match: ignore-case
hint: |
  监听端口可以提供初步线索；随后通过数据库客户端返回的服务信息确认产品名称。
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
title: 理解 SSH 转发模式
kind: question
prompt: |
  在 SSH 客户端一侧建立本地监听端点的转发模式叫什么？提交标准英文术语。
answer: "Local Port Forwarding"
match: ignore-case
hint: |
  参考 OpenSSH 客户端手册中不同 TCP 转发方式的监听位置。
~~~

~~~quiz
title: 获取数据库中的 Flag
kind: flag
prompt: |
  提交内部业务数据库中保存的完整 Flag。
answer: "TTP{4jqp6sz6nw6hi2kk}"
match: trim
hint: |
  成功建立数据库连接后，区分当前数据库、数据表和其中的业务记录。
~~~
