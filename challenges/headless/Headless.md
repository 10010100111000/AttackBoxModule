---
category: Linux Privilege Escalation
tags:
  - XSS
  - Command Injection
  - Sudo
  - PATH Hijacking
summary: "支持门户与系统维护流程连接了访客输入、内部浏览器和主机权限边界。"
level: medium
lab: htb-headless
---

Headless 的支持团队会审查访客提交的报告，主机维护脚本也被授权在高权限上下文中运行。请调查应用与主机之间的信任边界，最终取得目标系统的 root 权限。

~~~quiz
title: 定位公开支持入口
kind: question
prompt: |
  公开网站用于提交客服请求的 HTTP 路径是什么？
answer: "/support"
match: trim
hint: |
  从首页进入联系支持页面，检查表单提交到哪个路径。
~~~

~~~quiz
title: 识别报告中的请求头
kind: question
prompt: |
  管理员审查报告中，哪个 HTTP 请求头会被作为客户端信息展示？
answer: "User-Agent"
match: trim
hint: |
  对比普通请求与报告中展示的请求信息，留意客户端可以自行设置的请求头。
~~~

~~~quiz
title: 定位内部仪表板
kind: question
prompt: |
  网站内部系统健康报告页面的 HTTP 路径是什么？
answer: "/dashboard"
match: trim
hint: |
  从首页和支持流程观察内部功能的页面路由，并留意未登录时的访问控制。
~~~

~~~quiz
title: 确认 Web 服务运行身份
kind: question
prompt: |
  通过仪表板的命令执行行为确认，Web 应用进程以哪个 Linux 用户身份运行？
answer: "dvir"
match: trim
hint: |
  使用无害的身份查询命令检查实际进程执行上下文，不要把网站编辑权限与 Linux 用户身份混为一谈。
~~~

~~~quiz
title: 检查系统维护授权
kind: question
prompt: |
  在主机普通用户阶段，使用哪个命令查看当前账户获准执行的 sudo 规则？
answer: "sudo -l"
match: trim
hint: |
  使用 sudo 提供的权限枚举功能查看当前用户的授权范围。
~~~

~~~quiz
title: 定位系统检查程序
kind: question
prompt: |
  sudo 规则允许 dvir 无密码运行的系统检查程序完整路径是什么？
answer: "/usr/bin/syscheck"
match: trim
hint: |
  对照 sudo -l 的输出，确认获准执行的程序路径。
~~~

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{ekq6qe3f2n3kmppj}"
match: trim
hint: |
  从支持请求与内部报告处理流程开始，确认 dvir 用户身份后读取对应的 Flag。
~~~

~~~quiz
title: 获取 root Flag
kind: flag
prompt: |
  提交以 root 身份读取的完整 Flag。
answer: "TTP{oe5tcxd62l6ym2uv}"
match: trim
hint: |
  检查系统维护程序如何调用初始化脚本，以及该调用对当前工作目录的依赖。
~~~
