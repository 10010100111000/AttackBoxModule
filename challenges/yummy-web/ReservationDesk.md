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

请从公开站点开始，检查顾客会话与员工预订管理功能的安全边界，完成日历文件下载与预订管理流程的安全评估，并取得对应的 Flag。

**访问入口：** http://yummy.trytopwn.test/

请将靶机 IP 映射到 yummy.trytopwn.test。

~~~quiz
title: 确认日历文件下载路径
kind: question
prompt: |
  请求下载日历提醒文件时，服务器重定向到哪个 URL 路径前缀？只提交路径前缀。
answer: "/export/"
match: trim
hint: |
  观察日历提醒请求的 HTTP 响应，检查 Location 头指向的下载路径。
~~~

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
title: 识别日历文件的临时目录变量
kind: question
prompt: |
  阅读日历文件下载处理逻辑，服务器将请求的文件名与哪个变量保存的临时目录进行拼接？
answer: "temp_dir"
match: trim
hint: |
  查看文件下载处理逻辑中用于拼接请求文件名的路径变量。
~~~

~~~quiz
title: 获取日历导出流程中的 Flag
kind: flag
prompt: |
  完成对日历文件生成与下载流程的安全评估，读取应用内部文件中保存的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  比较日历文件下载请求与正常生成流程的路径处理，确认下载功能是否将访问范围限制在预期目录内。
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
title: 确认数据库监控脚本目录
kind: question
prompt: |
  MySQL 监控任务从哪个绝对路径查找待执行的 fixer 脚本？
answer: "/data/scripts"
match: trim
hint: |
  检查数据库服务的本地维护任务，关注它如何定位并选择待执行的脚本。
~~~

~~~quiz
title: 确认 MySQL 服务的 Linux 用户
kind: question
prompt: |
  MySQL 监控任务执行 fixer 脚本时，实际使用的 Linux 用户名是什么？
answer: "mysql"
match: trim
hint: |
  区分数据库连接使用的 SQL 用户与监控任务执行脚本时的操作系统身份。
~~~

~~~quiz
title: 获取 MySQL Flag
kind: flag
prompt: |
  取得 mysql Linux 用户的执行权限后，读取 /var/lib/mysql/mysql.txt，并提交文件中的完整 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
hint: |
  结合监控任务的执行身份与数据库目录的文件权限，确认该用户能够读取的目标文件。
~~~
