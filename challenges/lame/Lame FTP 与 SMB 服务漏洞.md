---
category: Linux Privilege Escalation
tags:
  - SMB
  - FTP
  - Command Injection
  - SUID
summary: "这台老主机保留着几项年代久远的网络服务。辨别真正可用的入口，再沿着主机上的权限边界找到最终目标。"
level: easy
lab: lame
---

这台主机看起来没什么复杂的业务，但并不是每个暴露出来的服务都值得继续追。先从网络侧收集信息，确认哪些入口确实能够利用；取得立足点后，再检查本地权限配置，完成对主机的控制。

~~~quiz
title: 匿名可写的 SMB 共享
kind: question
prompt: |
  SMB 共享列表中，允许匿名用户写入文件的共享名称是什么？
answer: "tmp"
match: trim
hint: |
  对比共享列表与实际访问权限，不要只根据共享名称判断是否可写。
~~~

~~~quiz
title: Samba 服务版本
kind: question
prompt: |
  目标 SMB 服务实际运行的 Samba 版本号是什么？
answer: "3.0.20"
match: trim
hint: |
  结合 SMB 服务的版本响应与协议协商结果确认版本。
~~~

~~~quiz
title: 远程编译服务
kind: question
prompt: |
  高位端口上运行的远程编译服务名称是什么？
answer: "distccd"
match: trim
hint: |
  不要只检查常见端口；留意服务识别结果中与编译任务有关的服务。
~~~

~~~quiz
title: 具有特殊权限的扫描工具版本
kind: question
prompt: |
  本地枚举中发现的 SUID 网络扫描工具，其版本号是什么？
answer: "4.53"
match: trim
hint: |
  检查 SUID 文件时，也要确认程序本身提供了哪些交互功能。
~~~

~~~quiz
title: 普通用户记录
kind: flag
prompt: |
  提交普通用户家目录中保存的完整 Flag。
answer: "TTP{lame_user_4d8a1e7c}"
match: trim
hint: |
  取得普通用户权限后，检查该用户能够访问的家目录内容。
~~~

~~~quiz
title: Root 权限记录
kind: flag
prompt: |
  提交主机 Root 权限目录中保存的完整 Flag。
answer: "TTP{lame_root_9f2c6b03}"
match: trim
hint: |
  从已有立足点重新检查本地权限边界，确认哪些程序能够以更高权限运行。
~~~
