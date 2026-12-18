---
category: Linux Privilege Escalation
tags:
  - SQLi
  - PHP Code Injection
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 竞拍应用账户与主机本地账户采用不同的访问策略，远程登录限制并不一定覆盖本地身份切换。
level: medium
lab: gavel
---

Gavel 竞拍平台运行在一台 Linux 主机上。请从目标初始状态开始调查应用与主机账户之间的权限边界，取得普通系统用户的访问权限及对应标记。

~~~quiz
title: 网站源码历史目录
kind: question
prompt: |
  网站公开暴露的哪个 Git 元数据目录可以用于恢复应用源码历史？
answer: "/.git/"
match: trim
hint: |
  检查 Web 服务公开目录中常见的版本控制元数据位置。
~~~

~~~quiz
title: PDO 模拟预处理配置
kind: question
prompt: |
  数据库连接中，启用模拟预处理语句的 PDO 属性常量是什么？
answer: "PDO::ATTR_EMULATE_PREPARES"
match: trim
hint: |
  从公开的应用源码历史检查数据库连接选项，留意 PDO 的预处理配置。
~~~

~~~quiz
title: 竞拍账户密码哈希算法
kind: question
prompt: |
  数据库中竞拍账户密码摘要使用的算法名称是什么？
answer: "bcrypt"
match: ignore-case
hint: |
  检查恢复出的密码摘要格式，识别其使用的标准哈希算法。
~~~

~~~quiz
title: 动态创建竞拍规则的函数
kind: question
prompt: |
  竞拍程序使用哪个 Runkit 函数，将保存的规则动态定义为 PHP 函数？
answer: "runkit_function_add"
match: trim
hint: |
  检查竞拍规则从保存到执行的处理过程，关注 PHP 扩展提供的动态函数接口。
~~~

~~~quiz
title: 竞拍管理账户
kind: question
prompt: |
  哪个账户在竞拍应用中拥有管理拍卖规则的权限？
answer: "auctioneer"
match: trim
hint: |
  对照恢复出的账户记录与应用中的角色字段，确认管理账户名称。
~~~

~~~quiz
title: 竞拍规则处理端点
kind: question
prompt: |
  玩家提交出价时，服务器通过哪个 PHP 端点处理并执行当前规则？
answer: "/includes/bid_handler.php"
match: trim
hint: |
  从正常出价表单追踪提交请求，确认服务端处理出价的请求路径。
~~~

~~~quiz
title: 竞拍规则的执行身份
kind: question
prompt: |
  Apache/PHP 处理竞拍请求时，规则代码以哪个 Linux 用户身份运行？
answer: "www-data"
match: ignore-case
hint: |
  通过规则执行上下文进行无害的身份查询，确认 Web 服务的实际运行账户。
~~~

~~~quiz
title: 被禁止通过 SSH 登录的账户
kind: question
prompt: |
  sshd 的用户访问规则明确禁止哪个账户通过 SSH 登录？
answer: "auctioneer"
match: trim
hint: |
  对照远程登录结果与 SSH 服务的用户访问规则，确认被拒绝的账户名称。
~~~

~~~quiz
title: 本地身份切换命令
kind: question
prompt: |
  已获得目标账户口令后，在本地交互会话中切换到该账户应使用哪个标准 Linux 命令？
answer: "su"
match: trim
hint: |
  区分远程 SSH 登录与本地账户切换，检查系统提供的身份切换工具。
~~~

~~~quiz
title: 竞拍库存审计记录
kind: flag
prompt: |
  提交通过库存查询取得的完整审计记录 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  从应用账户数据入手，检查库存查询是否暴露了其他账户的记录。
~~~

~~~quiz
title: 竞拍应用服务账户标记
kind: flag
prompt: |
  提交竞拍应用服务运行账户能够读取的完整 Flag。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: |
  确认竞拍规则执行时所使用的系统身份，以及该身份能够访问的资源。
~~~

~~~quiz
title: 普通系统用户访问标记
kind: flag
prompt: |
  提交目标主机普通系统用户持有的完整 User Flag。
answer: "TTP{gavelcusr2m4p7xy}"
match: trim
hint: |
  核实账户的远程登录限制与本地切换权限，确认切换后的实际身份及其访问范围。
~~~
