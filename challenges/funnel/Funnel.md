---
category: Linux Fundamentals
tags:
  - FTP
  - SSH
  - Credential Reuse
  - Port Forwarding
  - Database Enumeration
summary: "运维团队同时维护文件传输、远程接入和内部数据服务，外部访问是否会影响核心业务资料？"
level: easy
lab: funnel
---

某运维团队为日常工作提供文件传输与远程接入服务。请从靶机 IP 开始进行服务侦察，检查公开文件资料、员工账户与内部数据库之间的访问边界，最终取得数据库中的 Flag。

本题不需要 hosts 映射。数据库服务只监听目标主机的本地回环地址，需要通过 SSH 隧道从攻击机访问。

~~~quiz
title: 发现 FTP 公开目录
kind: question
prompt: |
  匿名 FTP 登录后，存放邮件备份资料的目录叫什么？
answer: "mail_backup"
match: trim
hint: |
  登录 FTP 后先查看根目录的列表，再进入包含邮件资料的目录。
~~~

~~~quiz
title: 读取默认密码策略
kind: question
prompt: |
  密码策略 PDF 指定的新员工默认密码是什么？请保留大小写和特殊字符。
answer: "funnel123#!#"
match: trim
hint: |
  从 FTP 取得 password_policy.pdf，阅读其中关于新员工账户初始化的说明。
~~~

~~~quiz
title: 识别未修改默认密码的账户
kind: question
prompt: |
  欢迎邮件列出的候选员工中，哪个账户仍接受密码策略中的默认密码？
answer: "christine"
match: ignore-case
hint: |
  将欢迎邮件中的收件人作为候选用户名，使用密码策略中的默认密码验证 SSH 登录。
~~~

~~~quiz
title: 识别内部数据库服务
kind: question
prompt: |
  目标主机上监听 TCP 5432 的数据库服务是什么？
answer: "PostgreSQL"
match: ignore-case
hint: |
  登录后检查 TCP 监听套接字，并结合服务端口识别数据库产品。
~~~

~~~quiz
title: 确认数据库监听地址
kind: question
prompt: |
  PostgreSQL 服务绑定在哪个 IPv4 地址上？
answer: "127.0.0.1"
match: trim
hint: |
  查看监听套接字的 Local Address；注意区分回环地址与对外网卡地址。
~~~

~~~quiz
title: 选择 SSH 转发模式
kind: question
prompt: |
  要在攻击机本地创建监听端口，并通过 SSH 将流量转发到目标机的 PostgreSQL 服务，应使用哪种转发模式？
answer: "Local Port Forwarding"
match: ignore-case
hint: |
  对照 OpenSSH 手册中 -L 与 -R 的监听端点位置。
~~~

~~~quiz
title: 定位存放 Flag 的数据库
kind: question
prompt: |
  连接 PostgreSQL 后，哪个数据库保存了本题的 Flag？
answer: "secrets"
match: ignore-case
hint: |
  使用 PostgreSQL 的数据库列表命令检查当前实例中的数据库名称，再连接目标数据库。
~~~

~~~quiz
title: 获取数据库中的 Flag
kind: flag
prompt: |
  提交内部业务数据库中保存的完整 Flag。
answer: "TTP{4jqp6sz6nw6hi2kk}"
match: trim
hint: |
  进入 secrets 数据库后，枚举其中的数据表和记录，找到保存的 Flag。
~~~
