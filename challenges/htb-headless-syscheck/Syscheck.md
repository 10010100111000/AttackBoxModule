---
category: Linux Privilege Escalation
tags:
  - Sudo
  - PATH Hijacking
summary: "系统维护工具为普通用户提供了有限的 sudo 授权，请检查其执行路径和工作目录边界。"
level: medium
lab: htb-headless
---

Headless 的主机维护脚本由 root 权限执行，但其中的脚本调用依赖当前工作目录。调查支持服务、报告处理和主机账户权限，最终取得目标系统的 root 权限。

~~~quiz
title: 枚举当前账户的 sudo 权限
kind: question
prompt: |
  在 Linux 中，用于列出当前用户 sudo 授权规则的命令是什么？
answer: "sudo -l"
match: trim
hint: |
  使用 sudo 自带的权限枚举选项，而不是直接猜测可执行程序。
~~~

~~~quiz
title: 确认获准执行的维护程序
kind: question
prompt: |
  dvir 可以无密码执行的系统检查程序完整路径是什么？
answer: "/usr/bin/syscheck"
match: trim
hint: |
  查看 sudo -l 输出中的完整程序路径。
~~~

~~~quiz
title: 检查维护脚本的相对路径调用
kind: question
prompt: |
  syscheck 用于启动数据库初始化脚本时，使用的相对路径是什么？
answer: "./initdb.sh"
match: trim
hint: |
  阅读 /usr/bin/syscheck，区分以绝对路径调用的系统工具与依赖当前工作目录的脚本。
~~~

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户 dvir 对应的完整 Flag。
answer: "TTP{ekq6qe3f2n3kmppj}"
match: trim
hint: |
  先完成支持请求与内部报告处理流程，取得 dvir 身份后读取该用户的 Flag。
~~~

~~~quiz
title: 获取 root Flag
kind: flag
prompt: |
  提交以 root 身份读取的完整 Flag。
answer: "TTP{oe5tcxd62l6ym2uv}"
match: trim
hint: |
  检查系统检查程序运行时的有效身份，以及它如何解析当前工作目录中的初始化脚本。
~~~
