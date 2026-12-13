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

请从靶机初始状态开始，调查对外服务与业务入口，逐步检查应用、数据库和主机维护功能的权限边界。完成评估后，分别提交网站服务器、预订数据库、普通 Linux 用户和系统管理员对应的 Flag。请自行发现目标对外提供的服务和必要的访问名称。

~~~quiz
title: 网站服务器上的 Flag
kind: flag
prompt: |
  通过预订网站开展安全评估，找到并提交运行该网站的服务器上保存的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  检查日历导出功能如何处理用户请求的文件名，以及返回内容是否超出正常预订业务范围。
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
title: 识别预订排序参数
kind: question
prompt: |
  员工预订后台的排序请求中，控制排序方式的 HTTP 参数名称是什么？
answer: "sort"
match: trim
hint: |
  捕获切换预订列表排序方式时发出的请求，比较请求中的参数名称。
~~~

~~~quiz
title: 预订数据库中的 Flag
kind: flag
prompt: |
  找到并提交 Yummy 预订业务所使用的数据库中保存的完整 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
hint: |
  检查员工预订管理功能如何查询和返回数据，留意正常页面之外是否还存在可访问的业务记录。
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
title: 质量保障人员的个人账户
kind: flag
prompt: |
  请提交 Yummy 主机上质量保障人员的普通 Linux 账户所持有的完整 User Flag。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
hint: |
  关注质量保障测试资料中的历史记录，以及主机备份任务实际使用的系统身份。
~~~

~~~quiz
title: 确认维护操作的目标账户
kind: question
prompt: |
  质量保障人员的 sudo 规则允许将 hg pull 操作以哪个 Linux 用户身份执行？
answer: "dev"
match: trim
hint: |
  查看质量保障人员账户的 sudo 授权项，确认该操作指定的目标用户。
~~~

~~~quiz
title: 识别系统维护程序
kind: question
prompt: |
  dev 账户获准以 root 身份运行的文件同步程序是什么？请提交程序名称。
answer: "rsync"
match: trim
hint: |
  检查 dev 账户的 sudo 授权列表，关注获准以 root 身份运行的文件同步工具。
~~~

~~~quiz
title: 系统管理员 Flag
kind: flag
prompt: |
  提交 Yummy 主机系统管理员权限下的完整 Root Flag。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
hint: |
  核对普通账户可调用的维护操作，以及系统管理员对文件部署流程的信任边界。
~~~
