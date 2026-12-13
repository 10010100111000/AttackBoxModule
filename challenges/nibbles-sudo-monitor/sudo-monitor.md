---
category: Linux Privilege Escalation
tags:
  - File Upload
  - Sudo
summary: "小博客也有自己的日常维护工作。"
level: easy
lab: nibbles
---

# 博客日常维护

打开 Nibbles，最先看到的只有一句问候。站长还在这台服务器上维护着自己的小博客。

~~~quiz
title: 博客目录
kind: question
prompt: |
  首页注释中的博客目录路径是什么？保留开头和结尾的斜杠。
answer: "/nibbleblog/"
match: trim
hint: |
  请按目录路径作答，不附带协议和主机名。
~~~

~~~quiz
title: 博客版本
kind: question
prompt: |
  博客的版本说明中列出的完整版本号是什么？省略开头的 v。
answer: "4.0.3"
match: trim
hint: |
  请填写博客软件的版本，保留各段数字之间的点。
~~~

~~~quiz
title: 博客服务的系统账户
kind: question
prompt: |
  处理博客 PHP 请求的进程属于哪个 Linux 账户？
answer: "nibbler"
match: trim
hint: |
  博客管理员是应用角色，运行 PHP 的进程另有系统身份。
~~~

~~~quiz
title: 确认 sudo 授权脚本
kind: question
prompt: |
  本题维护策略列出的脚本绝对路径是什么？
answer: "/home/nibbler/personal/stuff/monitor.sh"
match: trim
hint: |
  请填写脚本的绝对路径，保留扩展名，不附带参数。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{yd32cufqisf4bai6}"
match: trim
~~~
