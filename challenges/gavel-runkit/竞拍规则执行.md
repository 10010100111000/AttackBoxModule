---
category: Web Security
tags:
  - SQLi
  - PHP Code Injection
summary: 竞拍管理员可以维护出价规则。规则保存后的执行边界需要重新评估。
level: medium
lab: gavel
---

Gavel 允许竞拍管理员为拍卖项目调整出价规则。请检查规则从保存到执行的处理过程，确认普通竞拍请求是否会触发超出预期的代码行为，并取得相关审计记录与应用服务账户的标记。

**访问入口：** `http://<靶机IP>/`

~~~quiz
title: 网站源码历史目录
kind: question
prompt: |
  网站公开暴露的哪个 Git 元数据目录可以用于恢复应用源码历史？
answer: "/.git/"
match: trim
hint: |
  从 Web 服务公开内容入手，检查常见的版本控制元数据位置。
~~~

~~~quiz
title: PDO 模拟预处理配置
kind: question
prompt: |
  数据库连接中，启用模拟预处理语句的 PDO 属性常量是什么？
answer: "PDO::ATTR_EMULATE_PREPARES"
match: trim
hint: |
  检查公开源码中的数据库连接选项，留意 PDO 的预处理配置。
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
title: 动态创建竞拍规则的函数
kind: question
prompt: |
  竞拍程序使用哪个 Runkit 函数，将保存的规则动态定义为 PHP 函数？
answer: "runkit_function_add"
match: trim
hint: |
  检查规则从数据库读取后如何变成可调用函数，留意负责创建函数的扩展 API。
~~~

~~~quiz
title: 触发竞拍规则的请求端点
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
  通过规则执行上下文进行无害的身份查询，并核实 Web 服务进程的运行账户。
~~~

~~~quiz
title: 竞拍库存审计记录
kind: flag
prompt: |
  提交通过库存查询取得的完整审计记录 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  检查库存查询对排序条件和账户标识的处理，确认是否能读取当前账户之外的记录。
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
