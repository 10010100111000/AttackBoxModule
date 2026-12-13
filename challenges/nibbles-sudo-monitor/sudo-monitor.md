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
title: 定位博客应用目录
kind: question
prompt: |
  首页 HTML 源码中的注释指向了哪个应用目录？
answer: "/nibbleblog/"
match: trim
hint: |
  检查首页原始 HTML，留意页面源码中不显示在正常页面上的信息。
~~~

~~~quiz
title: 确认 CMS 版本
kind: question
prompt: |
  Nibbleblog 公开版本文件显示的版本号是什么？提交版本号，不包含前缀 v。
answer: "4.0.3"
match: trim
hint: |
  在发现的应用目录中查看公开版本说明文件。
~~~

~~~quiz
title: 识别后台账户
kind: question
prompt: |
  Nibbleblog 用户资料中登记的管理员用户名是什么？
answer: "admin"
match: trim
hint: |
  检查应用公开的用户资料文件，区分账户标识与站点配置中的名称。
~~~

~~~quiz
title: 确认 PHP 执行用户
kind: question
prompt: |
  通过博客应用执行系统命令后，命令实际以哪个 Linux 用户身份运行？
answer: "nibbler"
match: trim
hint: |
  通过应用的实际执行结果确认操作系统用户，不要将 Web 管理员账户与 Linux 用户混为一谈。
~~~

~~~quiz
title: 定位维护归档
kind: question
prompt: |
  nibbler 用户的 home 目录中，包含维护脚本的压缩归档文件名是什么？
answer: "personal.zip"
match: trim
hint: |
  列出用户 home 目录中的文件，检查尚未展开的归档内容。
~~~

~~~quiz
title: 确认 sudo 授权脚本
kind: question
prompt: |
  sudo 规则允许 nibbler 以 root 身份执行的脚本，其完整绝对路径是什么？
answer: "/home/nibbler/personal/stuff/monitor.sh"
match: trim
hint: |
  展开维护归档后，再检查 sudo -l 的输出，并核对被授权执行的完整路径。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{yd32cufqisf4bai6}"
match: trim
hint: |
  sudo 限制的是可执行文件路径。继续检查该文件及其父目录的所有者、写权限和实际执行身份。
~~~
