---
category: Linux Privilege Escalation
tags:
  - Blind XSS
  - Command Injection
  - Sudo
  - Relative Path Hijacking
summary: "支持门户与内部运维流程处理不同来源的信息，请检查跨身份业务边界。"
level: medium
lab: htb-headless
---

Headless 的公开网站仍在建设中，支持团队已开放联系表单。请从靶机初始状态开始，检查支持请求、内部报告处理和系统维护流程，完成主机普通用户与系统管理员两个阶段。

**公开入口：** `http://<靶机 IP>:5000/`。可直接通过靶机 IP 和端口访问，无需先进行端口侦察或配置 hosts。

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
  使用无害的身份查询命令检查实际进程执行上下文，不要把网站管理员角色与 Linux 用户混为一谈。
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
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: |
  从支持请求与内部报告处理流程开始，确认普通用户身份后读取对应的 Flag。
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: |
  检查系统维护程序如何调用初始化脚本，以及该调用对当前工作目录的依赖。
~~~
