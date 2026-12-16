---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - File Upload
  - Credential Reuse
  - Sudo
summary: BASE 企业门户提供公开业务与文件管理服务。完成从 Web 入口到主机权限边界的安全评估。
level: easy
lab: base
---

BASE 企业门户承担着对外业务展示和文件管理工作。网站团队准备进行一次系统交接，希望确认公开服务、用户账户和主机权限配置都处于可控状态。

你受邀负责这次安全检查。目前你只获得了目标主机的网络访问权限。请完成评估，分别取得 User 和 root 阶段的 Flag。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 登录凭据比较函数
kind: question
prompt: |
  登录处理程序使用哪个 PHP 函数比较用户名和密码？
answer: "strcmp"
hint: |
  查看登录页面相关文件，留意程序如何比较用户提交的凭据。
match: trim
~~~

~~~quiz
title: 编辑器遗留文件
kind: question
prompt: |
  登录目录中暴露的 Vim 交换文件使用什么扩展名？
answer: ".swp"
hint: |
  留意登录目录中除正常页面文件以外的编辑器遗留文件。
match: trim
~~~

~~~quiz
title: 参数类型不匹配时的返回值
kind: question
prompt: |
  在靶机使用的 PHP 7.2 中，strcmp() 收到数组参数而不是字符串时返回什么值？
answer: "NULL"
hint: |
  结合 PHP 版本，确认参数类型不符合函数要求时的处理结果。
match: trim
~~~

~~~quiz
title: 文件上传保存位置
kind: question
prompt: |
  文件上传处理程序将上传内容保存到哪个 Web 路径？
answer: "/_uploaded/"
hint: |
  留意上传处理程序如何构造文件保存位置。
match: trim
~~~

~~~quiz
title: Web 服务运行账户
kind: question
prompt: |
  通过上传的 PHP 文件执行命令时，命令实际以哪个系统账户运行？
answer: "www-data"
hint: |
  通过实际执行结果确认命令的有效身份，不要仅根据页面显示的用户名判断。
match: trim
~~~

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  完成初始 Web 访问后，提交本机 User Flag 的完整值。
answer: "TTP{hnssssicuympcbde}"
match: trim
hint: |
  获得 Web 服务端执行能力后，检查当前身份能够读取的用户资料。
~~~

~~~quiz
title: 凭据复用账户
kind: question
prompt: |
  Web 应用配置中发现的密码被哪个本地账户复用？
answer: "john"
hint: |
  将应用配置中发现的凭据与主机上的本地账户进行核对。
match: trim
~~~

~~~quiz
title: sudo 授权程序
kind: question
prompt: |
  john 可以通过 sudo 执行哪个程序？
answer: "/usr/bin/find"
hint: |
  检查 john 当前可用的 sudo 授权。
match: trim
~~~

~~~quiz
title: find 命令执行选项
kind: question
prompt: |
  GNU find 使用哪个选项执行外部命令？
answer: "-exec"
hint: |
  查看 find 对执行表达式的支持。
match: trim
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  完成主机本地权限提升，取得 root 权限并提交完整 Root Flag。
answer: "TTP{zo3rnievhwviea3c}"
match: trim
hint: |
  重新检查 john 获得的 sudo 权限，确认授权程序能够执行哪些操作。
~~~
