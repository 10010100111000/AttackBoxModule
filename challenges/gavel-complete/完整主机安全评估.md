---
category: Linux Privilege Escalation
tags:
  - SQLi
  - PHP Code Injection
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 竞拍平台的应用逻辑与主机维护流程相互关联，整台主机的权限边界需要接受完整评估。
level: hard
lab: gavel
---

Gavel 竞拍平台承载着用户账户、库存与竞拍规则。请从目标初始状态开始，独立评估应用与主机之间的安全边界，最终取得目标系统的 root 权限。

~~~quiz
title: 网站源码历史目录
kind: question
prompt: |
  网站公开暴露的哪个 Git 元数据目录可以用于恢复应用源码历史？
answer: "/.git/"
match: trim
hint: |
  从 Web 服务的公开内容入手，检查常见的版本控制元数据位置。
~~~

~~~quiz
title: PDO 模拟预处理配置
kind: question
prompt: |
  数据库连接中，启用模拟预处理语句的 PDO 属性常量是什么？
answer: "PDO::ATTR_EMULATE_PREPARES"
match: trim
hint: |
  检查应用数据库连接选项，留意预处理语句的具体工作模式。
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
  追踪竞拍规则从管理页面保存到出价请求执行的过程，关注动态函数创建接口。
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
title: 维护工具授权组
kind: question
prompt: |
  哪个 Linux 组允许 auctioneer 使用本地维护工具？
answer: "gavel-seller"
match: trim
hint: |
  结合账户组列表与维护工具的文件属组和权限，确认授权所依据的组名称。
~~~

~~~quiz
title: 本地维护工具路径
kind: question
prompt: |
  auctioneer 用于向特权守护进程提交维护资料的可执行文件完整路径是什么？
answer: "/usr/local/bin/gavel-util"
match: trim
hint: |
  检查当前账户的可执行文件搜索路径与维护工具的文件权限。
~~~

~~~quiz
title: 本地守护进程通信接口
kind: question
prompt: |
  本地维护客户端通过哪个 Unix Domain Socket 与守护进程通信？
answer: "/var/run/gaveld.sock"
match: trim
hint: |
  检查维护客户端与本地服务建立连接时使用的 Unix Socket 地址。
~~~

~~~quiz
title: PHP 配置选择环境变量
kind: question
prompt: |
  哪个环境变量可以指定守护进程运行 PHP 规则时使用的配置文件？
answer: "RULE_PATH"
match: trim
hint: |
  分析维护客户端传递给守护进程的环境信息，以及守护进程选择 PHP 配置的方式。
~~~

~~~quiz
title: PHP 沙箱函数限制配置项
kind: question
prompt: |
  PHP 配置文件中，控制禁用函数列表的配置项是什么？
answer: "disable_functions"
match: trim
hint: |
  检查沙箱使用的 PHP 配置，找到控制可调用函数列表的设置项。
~~~

~~~quiz
title: 竞拍库存审计记录
kind: flag
prompt: |
  提交通过库存查询取得的完整审计记录 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  检查库存查询对排序条件和账户标识的处理，确认是否能读取其他账户的记录。
~~~

~~~quiz
title: 竞拍应用服务账户标记
kind: flag
prompt: |
  提交竞拍应用服务运行账户能够读取的完整 Flag。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: |
  关注竞拍规则的执行上下文，以及规则内容对服务端运行环境的影响。
~~~

~~~quiz
title: 普通系统用户访问标记
kind: flag
prompt: |
  提交目标主机普通系统用户持有的完整 User Flag。
answer: "TTP{gavelcusr2m4p7xy}"
match: trim
hint: |
  检查账户的远程登录限制与本地身份切换权限，确认普通用户身份的访问范围。
~~~

~~~quiz
title: root 用户的系统访问标记
kind: flag
prompt: |
  取得目标主机 root 权限后，提交完整 Root Flag。
answer: "TTP{gaveldroot2m4p7x}"
match: trim
hint: |
  关注维护客户端传递的环境信息，以及特权守护进程如何选择执行 PHP 规则时使用的配置。
~~~
