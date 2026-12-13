---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Command Injection
summary: "一张简单的首页和一项日常检查共用这台主机。"
level: medium
lab: shocker
---

# 网站与主机

这台服务器的首页很简单。为了方便日常值班，维护人员还保留了一项查看服务器状态的功能。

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
title: 普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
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
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{52pixevt4yc2rhwz}"
match: trim
hint: |
  核对当前账户的系统管理授权范围，以及获准执行的程序具有什么能力。
~~~
