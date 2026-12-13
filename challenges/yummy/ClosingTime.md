---
category: Linux Privilege Escalation
tags:
  - Path Traversal
  - JWT
  - SQLi
  - Credential Reuse
  - SSH
  - Sudo
  - Cron
summary: 餐厅预订平台将 Web 业务、数据库和主机维护任务部署在同一环境中。请检查不同服务身份与系统账户之间的权限边界。
level: hard
lab: yummy
---

Yummy 是一家提供在线预约和日历提醒的餐厅平台。顾客可以注册账户、预约座位并查看自己的预约记录，员工则通过管理界面维护预订。

请从靶机初始状态开始，调查对外服务与业务入口，逐步检查应用、数据库和主机维护功能的权限边界。完成评估后，分别读取网站应用、MySQL 服务、质量保障人员和系统管理员对应的 Flag。请自行发现目标对外提供的服务和必要的访问名称。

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

~~~quiz
title: 识别 QA 测试仓库的版本控制系统
kind: question
prompt: |
  质量保障测试仓库使用的版本控制系统是什么？请提交产品的标准英文名称。
answer: "Mercurial"
match: trim
hint: |
  检查质量保障测试项目的版本控制元数据和历史记录格式，区分它与 Git 的目录结构。
~~~

~~~quiz
title: 读取 QA 用户的 Flag 文件
kind: flag
prompt: |
  取得 qa 用户的 SSH 登录权限后，读取 /home/qa/user.txt，并提交文件中的完整 Flag。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
hint: |
  关注质量保障测试资料中的历史记录，以及主机备份任务实际使用的系统身份。
~~~

~~~quiz
title: 确认维护操作的目标账户
kind: question
prompt: |
  qa 用户的 sudo 规则允许将 hg pull 操作以哪个 Linux 用户身份执行？
answer: "dev"
match: trim
hint: |
  查看 qa 账户的 sudo 授权项，确认该操作指定的目标用户。
~~~

~~~quiz
title: 识别系统维护程序
kind: question
prompt: |
  dev 用户获准以 root 身份运行的文件同步程序是什么？请提交程序名称。
answer: "rsync"
match: trim
hint: |
  检查 dev 用户的 sudo 授权列表，关注获准以 root 身份运行的文件同步工具。
~~~

~~~quiz
title: 读取 Root Flag 文件
kind: flag
prompt: |
  取得 root 权限后，读取 /root/root.txt，并提交文件中的完整 Flag。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
hint: |
  核对普通账户可调用的维护操作，以及系统管理员对文件部署流程的信任边界。
~~~
