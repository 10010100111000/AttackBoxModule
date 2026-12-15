---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Relative Path Hijacking
  - Bash
  - Linux Privilege Escalation
summary: "系统维护工具为普通用户提供了有限的管理权限，请检查其执行路径和工作目录边界。"
level: medium
lab: htb-headless
---

Headless 的系统维护流程允许普通用户执行指定的系统检查程序。请从靶机初始状态开始，独立完成公开支持门户、内部报告处理和主机普通用户阶段，再检查系统维护程序的权限与执行路径，最终取得系统管理员 Flag。

**公开入口：** `http://<靶机 IP>:5000/`。可直接通过靶机 IP 和端口访问，无需先进行端口侦察或配置 hosts。

本题包含完整的前置访问路径，不依赖 Report Review Challenge 的完成状态或其他 Challenge 的提交结果。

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
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: |
  检查系统检查程序运行时的有效身份，以及它如何解析当前工作目录中的初始化脚本。
~~~
