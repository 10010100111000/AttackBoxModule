---
category: Linux Privilege Escalation
tags:
  - Shellshock
  - Sudo
  - Command Injection
summary: 一份维护工单要求重新核对 Linux 主机的本地权限配置。
level: easy
lab: shocker
---

某台 Linux 服务器即将进行维护交接。负责人希望确认现有账户权限是否符合预期，但没有提供完整的检查记录。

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
title: shelly 用户 Flag
kind: flag
prompt: |
  提交 shelly 用户主目录中保存的完整 User Flag。
answer: "TTP{g3fqu7mopyf6k3fl}"
match: trim
hint: |
  从目标主机的公开服务开始调查，确认 CGI 脚本的实际执行身份，并取得该身份可读取的用户阶段 Flag。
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
title: 获取 Root Flag
kind: flag
prompt: |
  取得 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{52pixevt4yc2rhwz}"
match: trim
hint: |
  取得 shelly 的 CGI 执行上下文后，核对 sudo 授权的运行身份，研究 Perl 解释器在 root 权限下能够执行的操作。
~~~
