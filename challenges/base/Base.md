---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - File Upload
  - Credential Reuse
  - Sudo
summary: 从企业门户的公开服务开始，调查访问控制、账户边界与主机权限配置，取得 User Flag 和 Root Flag。
level: easy
lab: base
---

BASE 是一家企业对外提供业务展示和文件服务的门户。网站包含公开业务页面及需要身份验证的文件管理功能。

你受邀对该系统进行一次安全评估。目前只掌握目标主机的网络访问权限。

请调查目标暴露的服务及其业务功能，检查访问控制和主机安全边界，并分别取得 User Flag 和 Root Flag。

~~~quiz
title: 识别登录比较函数
kind: question
prompt: |
  登录处理程序使用哪个 PHP 函数比较用户名和密码？
answer: "strcmp"
hint: |
  检查登录目录中公开的编辑器备份文件，关注凭据比较逻辑。
match: trim
~~~

~~~quiz
title: 识别编辑器备份文件
kind: question
prompt: |
  暴露的 Vim 交换文件使用什么扩展名？
answer: ".swp"
hint: |
  观察登录目录列表中的临时文件命名特征。
match: trim
~~~

~~~quiz
title: 判断参数类型错误的返回值
kind: question
prompt: |
  在 PHP 7.2 中，strcmp() 收到数组参数而不是字符串时返回什么值？
answer: "NULL"
hint: |
  从 PHP 响应头确认运行时版本，再查阅 strcmp() 对非字符串参数的处理；注意调用方使用的是宽松比较。
match: trim
~~~

~~~quiz
title: 识别上传目录
kind: question
prompt: |
  上传处理程序将文件保存到哪个 Web 路径？
answer: "/_uploaded/"
hint: |
  上传文件后，使用目录枚举工具检查站点是否出现新的公开目录。较短的字典可能遗漏以下划线开头的目录。
match: trim
~~~

~~~quiz
title: 验证 Web 执行身份
kind: question
prompt: |
  通过上传的 PHP 文件执行命令时，Web 服务使用哪个系统账户？
answer: "www-data"
hint: |
  使用上传文件执行身份查询命令，并检查 Apache worker 的运行用户。
match: trim
~~~

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  通过 Web 执行上下文读取 User Flag，并提交完整值。
answer: "TTP{hnssssicuympcbde}"
match: trim
hint: |
  取得 Web 执行上下文后，继续检查当前主机上可访问的用户文件。
~~~

~~~quiz
title: 发现凭据复用账户
kind: question
prompt: |
  Web 应用配置中发现的密码被哪个本地账户复用？
answer: "john"
hint: |
  将配置文件中发现的凭据与主机上的本地账户进行关联。
match: trim
~~~

~~~quiz
title: 识别 sudo 授权程序
kind: question
prompt: |
  john 可以通过 sudo 执行哪个程序？
answer: "/usr/bin/find"
hint: |
  以 john 的身份检查 sudo 授权规则。
match: trim
~~~

~~~quiz
title: 识别 find 命令执行选项
kind: question
prompt: |
  GNU find 使用哪个选项执行外部命令？
answer: "-exec"
hint: |
  检查 find 的命令执行表达式。
match: trim
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  通过本地权限提升取得 Root Flag，并提交完整值。
answer: "TTP{zo3rnievhwviea3c}"
match: trim
hint: |
  检查 john 的 sudo 授权，并确认允许执行的程序及其功能。
~~~
