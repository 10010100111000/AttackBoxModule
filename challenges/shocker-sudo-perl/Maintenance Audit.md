---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Command Injection
summary: 从公开服务开始，核查普通用户与系统管理权限之间的边界。
level: easy
lab: shocker
---

某台 Linux 服务器为维护工作配置了本地管理授权。管理员希望了解普通账户的权限是否真的受到限制。

请从靶机初始状态开始调查公开服务，建立普通用户的立足点，并核查本机管理权限。最终提交 Root Flag。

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
title: 识别授权程序
kind: question
prompt: |
  当前用户获准以 root 身份运行的程序绝对路径是什么？
answer: "/usr/bin/perl"
match: trim
hint: |
  查看 sudo 授权规则中的命令字段，提交完整路径而不是程序简称。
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
title: Maintenance Access
kind: flag
prompt: |
  提交目标主机的完整 Root Flag。
answer: "TTP{52pixevt4yc2rhwz}"
match: trim
hint: |
  核对当前账户的系统管理授权范围，以及获准执行的程序具有什么能力。
~~~
