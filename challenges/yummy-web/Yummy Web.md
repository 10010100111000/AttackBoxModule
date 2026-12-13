---
category: Web Security
tags:
  - Path Traversal
  - JWT
  - SQLi
summary: Yummy 的顾客可以管理预订并下载日历提醒。检查文件下载、会话认证和员工预订管理功能的安全边界。
level: hard
lab: yummy
---

Yummy 是一家提供在线餐厅预订服务的网站。顾客可以注册账户、预约座位并下载日历提醒，员工则通过后台管理预订记录。

请从正常的预订和日历下载流程开始，检查服务器端文件访问与会话认证机制。取得员工管理界面的访问权限后，继续评估预订查询功能及其对数据库服务的影响，最终完成 Web 与 MySQL 服务边界的安全测试。

**访问入口：** http://yummy.trytopwn.test/

请将靶机 IP 映射到 `yummy.trytopwn.test`。本题通过 HTTP 请求和本地分析工具完成，不要求 SSH 登录或取得交互式 Linux Shell。

~~~quiz
title: 确认日历文件下载接口
kind: question
prompt: |
  请求下载日历提醒时，服务器重定向到哪个 URL 路径前缀？请提交完整路径前缀。
answer: "/export/"
match: trim
hint: |
  观察日历提醒请求的 HTTP 响应，检查 Location 头指向的下载地址。
~~~

~~~quiz
title: Web Flag
kind: flag
prompt: |
  利用日历文件下载功能检查服务器端文件访问边界，读取受保护的应用文件并提交其中的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  比较正常生成日历文件的请求与后续下载请求，检查服务器是否将文件名限制在本次生成的日历文件范围内。
~~~

~~~quiz
title: 确认 JWT 签名算法
kind: question
prompt: |
  登录后签发的会话 JWT 在 Header 中声明的签名算法是什么？请提交标准算法名称。
answer: "RS256"
match: trim
hint: |
  检查登录后收到的 X-AUTH-Token，解码 JWT Header 并查看 alg 字段。
~~~

~~~quiz
title: 识别 RSA 公钥模数参数
kind: question
prompt: |
  会话 JWT 中嵌入的 JWK 使用哪个字段保存 RSA 公钥模数？请提交字段名。
answer: "n"
match: trim
hint: |
  解码 JWT Payload，检查 jwk 对象中的 RSA 公钥参数。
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
title: 确认数据库文件写入权限
kind: question
prompt: |
  MySQL 使用 SELECT ... INTO OUTFILE 将查询结果写入服务器文件时，需要哪项全局权限？请提交权限名称。
answer: "FILE"
match: trim
hint: |
  检查应用数据库账户的授权，并对照 MySQL 对服务器端文件导出的权限要求。
~~~

~~~quiz
title: 确认数据库维护任务的执行身份
kind: question
prompt: |
  数据库监控任务执行 fixer 脚本时，使用的 Linux 用户名是什么？
answer: "mysql"
match: trim
hint: |
  检查数据库监控脚本如何启动 fixer，并区分 MySQL 连接账户与操作系统进程身份。
~~~

~~~quiz
title: MySQL 服务 Flag
kind: flag
prompt: |
  通过预订管理功能中的 SQL 注入触发数据库维护任务，以 mysql 服务身份读取 /var/lib/mysql/mysql.txt，并提交文件中的完整 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
hint: |
  关注数据库账户的文件写入能力，以及数据库监控任务如何处理脚本目录中的新文件。
~~~
