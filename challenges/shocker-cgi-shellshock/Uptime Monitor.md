---
category: Web Security
tags:
  - Command Injection
summary: 检查公开网站及其后台维护功能的执行边界。
level: hard
lab: shocker
---

目标是一台提供简单网站的 Linux 服务器。除了公开页面，站点还保留着供维护人员检查系统状态的功能。

你受委托从外部调查这个服务，确认后台功能是否会受到不可信请求的影响，并取得普通用户权限范围内的目标 Flag。从初始靶机开始，不提供预置账户。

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
title: CGI Environment
kind: flag
prompt: |
  提交从目标普通用户权限边界取得的完整 User Flag。
answer: "TTP{g3fqu7mopyf6k3fl}"
match: trim
hint: |
  先确认实际执行身份，再检查该用户可访问的文件。
~~~
