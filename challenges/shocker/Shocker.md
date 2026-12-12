---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Command Injection
summary: 从公开服务开始调查 Web 执行环境及 Linux 管理权限的安全边界。
level: medium
lab: shocker
---

一台 Linux 服务器提供简单的公开网站，并保留后台状态检查功能。你受委托对这台主机开展外部安全评估。

请从初始靶机的公开服务开始，确定后台功能的执行身份，再检查系统管理权限是否符合最小权限原则。依次提交 User Flag 和 Root Flag。

~~~quiz
title: 识别公开服务
kind: question
prompt: |
  目标对外提供 HTTP 服务的 TCP 端口是多少？
answer: "80"
match: trim
hint: |
  从目标开放的 TCP 服务入手，结合协议响应确认 Web 服务。
~~~

~~~quiz
title: 发现维护脚本
kind: question
prompt: |
  负责返回系统运行时间的脚本文件名是什么？请包含文件扩展名。
answer: "user.sh"
match: trim
hint: |
  首页没有列出维护入口；观察 Web 服务器中未链接的资源及正常响应内容。
~~~

~~~quiz
title: 确认执行身份
kind: question
prompt: |
  确认后台脚本的执行上下文后，实际运行该脚本的 Linux 用户名是什么？
answer: "shelly"
match: trim
hint: |
  区分 Web 页面中的名称与系统实际报告的进程执行身份。
~~~

~~~quiz
title: 获取用户权限 (User Flag)
kind: flag
prompt: |
  提交从目标普通用户权限边界取得的完整 User Flag。
answer: "TTP{g3fqu7mopyf6k3fl}"
match: trim
hint: |
  先确认实际执行身份，再检查该用户可访问的文件。
~~~

~~~quiz
title: 检查授权策略
kind: question
prompt: |
  在当前用户的 sudo 授权列表中，表示无需密码的权限标签是什么？
answer: "NOPASSWD"
match: trim
hint: |
  关注授权列表中位于目标身份和允许程序之间的策略标签。
~~~

~~~quiz
title: 识别授权程序
kind: question
prompt: |
  当前用户被允许以 root 身份运行的程序的绝对路径是什么？
answer: "/usr/bin/perl"
match: trim
hint: |
  检查本机实际列出的管理授权，提交完整路径而非程序简称。
~~~

~~~quiz
title: 系统特权提升 (Root Flag)
kind: flag
prompt: |
  提交目标主机的完整 Root Flag。
answer: "TTP{52pixevt4yc2rhwz}"
match: trim
hint: |
  核对当前账户的系统管理授权范围，以及获准执行的程序具有什么能力。
~~~
