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

请从靶机初始状态开始，调查对外服务与业务入口，逐步检查应用、数据库和主机维护功能的权限边界。完成评估后，分别读取网站服务、MySQL 服务、质量保障人员和系统管理员对应的 Flag。请自行发现目标对外提供的服务和必要的访问名称。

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
