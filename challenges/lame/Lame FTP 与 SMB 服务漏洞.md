---
category: Linux Fundamentals
tags:
  - SMB
  - FTP
summary: "这台老机器只开了几个基础网络服务，别被表面的入口绕进去，找到真正能直接拿权限的那个。"
level: easy
lab: lame
---

目标主机没有开 Web 页面，只有几个常见的基础网络服务。扫一遍开放端口和版本信息，顺着能匿名访问或存在已知漏洞的服务往下挖，最后把普通用户和最高权限两个 Flag 都找出来。

~~~quiz
title: 开放的匿名共享名
kind: question
prompt: |
  在目标 SMB 服务暴露的共享列表中，允许匿名读写的共享名称是什么？
answer: "tmp"
match: trim
hint: |
  老版本 SMB 协议可能需要指定 `NT1` 客户端兼容选项才能完成协商和共享枚举。
~~~

~~~quiz
title: 存在远程命令执行的服务版本
kind: question
prompt: |
  目标 `139/445` 端口上实际运行且存在 `username map script` 命令执行漏洞的 Samba 版本号是什么？
answer: "3.0.20"
match: trim
hint: |
  看一眼 SMB 服务的版本响应或扫描结果，别把注意力全放在 FTP 的版本号上。
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交普通主机用户家目录下 `user.txt` 中的完整 Flag。
answer: "TTP{lame_user_4d8a1e7c}"
match: trim
hint: |
  拿到高权限执行后，去 `/home` 目录下找对应普通用户的记录文件。
~~~

~~~quiz
title: Root 权限记录
kind: flag
prompt: |
  提交 Root 权限目录下 `root.txt` 中的完整 Flag。
answer: "TTP{lame_root_9f2c6b03}"
match: trim
hint: |
  利用 SMB 认证映射脚本的命令注入（CVE-2007-2447）直接获取 `root` 权限。
~~~
