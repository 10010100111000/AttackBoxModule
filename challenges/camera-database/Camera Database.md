---
category: Web Security
tags:
  - SQLi
summary: "监控室每天都在使用的管理平台，还保存着哪些设备资料？"
level: hard
lab: pebbles
---

# 摄像头管理平台

监控室的工作人员每天都要查看摄像头画面。设备配置和监控记录由同一套管理平台维护。

访问入口为 `http://<靶机IP>/`。

~~~quiz
title: 监控软件名称
kind: question
prompt: |
  监控界面显示的应用名称是什么？请按产品名称的原始拼写作答。
answer: "ZoneMinder"
match: trim
hint: |
  区分摄像头的设备型号与管理这些设备的软件名称。
~~~

~~~quiz
title: 监控软件版本
kind: question
prompt: |
  这套监控软件的完整版本号是多少？只填版本号。
answer: "1.29.0"
match: trim
hint: |
  软件版本和主机操作系统版本是两个不同的值。
~~~

~~~quiz
title: 每页记录数
kind: question
prompt: |
  查看监控日志时，哪个表单字段表示一次请求最多返回多少条记录？只填字段名。
answer: "limit"
match: trim
hint: |
  每页条数决定一次显示多少条，起始位置决定从哪条开始。
~~~

~~~quiz
title: 监控网站的系统账户
kind: question
prompt: |
  处理监控网站请求的进程属于哪个 Linux 账户？
answer: "www-data"
match: trim
hint: |
  网页中的登录名、数据库用户名和 Linux 进程所属账户可能各不相同。
~~~

~~~quiz
title: 数据库服务身份
kind: question
prompt: |
  数据库服务进程属于哪个 Linux 账户？只填账户名。
answer: "root"
match: trim
hint: |
  应用连接数据库时使用的身份与系统运行数据库进程的身份可以不同。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{6iecahkppv6yo7pd}"
match: trim
hint: |
  服务进程的账户名称与该账户的 Flag 是两种不同的提交内容。
~~~
