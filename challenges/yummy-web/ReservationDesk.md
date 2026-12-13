---
category: Web Security
tags:
  - Path Traversal
  - JWT
  - SQLi
summary: 餐厅预订平台允许顾客管理预约，员工通过后台维护预订记录。请检查会话与预订数据处理的安全边界。
level: hard
lab: yummy
---

Yummy 是一家餐厅的在线预订平台。顾客可以注册账户、预约座位并查看自己的预约记录，员工则通过后台维护预订信息。

请从公开站点开始，检查顾客会话与员工预订管理功能的安全边界，取得网站服务和 MySQL 服务对应的两项 Flag。

**访问入口：** http://yummy.trytopwn.test/

请将靶机 IP 映射到 yummy.trytopwn.test。

~~~quiz
title: 确认会话令牌的签名算法
kind: question
prompt: |
  登录后签发的会话 JWT 在 Header 中声明的签名算法是什么？请提交标准算法名称。
answer: "RS256"
match: trim
hint: |
  检查登录后收到的会话令牌，解码 Header 并查看 alg 字段。
~~~

~~~quiz
title: 识别预订排序参数
kind: question
prompt: |
  员工预订管理页面通过哪个 GET 参数指定预订日期的排序方向？
answer: "o"
match: trim
hint: |
  捕获切换预订列表排序方式时发出的请求，查看 URL 查询字符串中的参数名称。
~~~

~~~quiz
title: 读取 Web Flag 文件
kind: flag
prompt: |
  取得 Web 服务的命令执行权限后，读取 /opt/app/flags/web.txt，并提交文件中的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  检查日历导出功能如何处理用户请求的文件名，以及服务进程能够访问的文件范围。
~~~

~~~quiz
title: 确认 MySQL 数据目录
kind: question
prompt: |
  查询 MySQL 的 @@datadir 系统变量，返回的目录路径是什么？
answer: "/var/lib/mysql/"
match: trim
hint: |
  使用数据库支持的系统变量检查数据目录，不要根据发行版习惯猜测路径。
~~~

~~~quiz
title: 确认 MySQL 服务的 Linux 用户
kind: question
prompt: |
  MySQL 服务进程在 Linux 系统中以哪个用户身份运行？
answer: "mysql"
match: trim
hint: |
  区分连接数据库时使用的 SQL 用户与运行数据库进程的 Linux 用户。
~~~

~~~quiz
title: 读取 MySQL Flag 文件
kind: flag
prompt: |
  取得 MySQL 服务进程对应的 Linux 用户权限后，读取 /var/lib/mysql/mysql.txt，并提交文件中的完整 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
hint: |
  检查数据库服务的文件访问能力，以及主机上以数据库服务身份运行的维护任务。
~~~
