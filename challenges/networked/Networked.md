---
category: Linux Privilege Escalation
level: easy
lab: networked
summary: 社区照片站点仍在试运行，上传记录与后台巡检都由同一台主机处理。
tags:
  - File Upload
  - Command Injection
  - Cron
  - Sudo
---

社区照片站点还在试运行，首页几乎没有内容。维护人员只留下了主机地址，并表示上传与图库功能尚未正式对外开放。

从最初的服务侦察开始，检查应用和主机上的正常业务，确认不同服务身份之间的权限边界。最终目标是取得这台主机的最高权限。

~~~quiz
title: 公开源码归档
kind: question
prompt: |
  Web 服务公开的源码归档文件位于哪个路径？
answer: "/backup/backup.tar"
hint: |
  检查 Web 服务公开的目录内容，留意可下载的归档文件。
match: trim
~~~

~~~quiz
title: Web 服务进程的访问证明
kind: flag
prompt: |
  提交在 Web 服务进程权限下取得的完整 Web Flag。
answer: "TTP{q7m2v5c4n6x3p2rs}"
hint: |
  确认代码执行时的实际进程身份，再检查该身份能够读取的内容。
match: trim
~~~

~~~quiz
title: 后台巡检身份
kind: question
prompt: |
  定时巡检脚本以哪个本地账户运行？
answer: "guly"
hint: |
  查看系统定时任务的执行用户，不要只看脚本文件的所有者。
match: trim
~~~

~~~quiz
title: guly 用户的主目录标记
kind: flag
prompt: |
  提交 guly 账户的完整 User Flag。
answer: "TTP{d6p3k7w2m5x4n7cq}"
hint: |
  获得低权限账户后，检查其主目录中的用户标记。
match: trim
~~~

~~~quiz
title: 网络接口配置程序
kind: question
prompt: |
  管理员维护脚本最终调用哪个程序应用接口配置？
answer: "/sbin/ifup"
hint: |
  追踪脚本写入配置文件后的最后一个外部命令。
match: trim
~~~

~~~quiz
title: 系统最高权限标记
kind: flag
prompt: |
  提交从系统最高权限上下文取得的完整 Root Flag。
answer: "TTP{z3n6r2x5c7m4p6vw}"
hint: |
  检查管理员脚本写入的配置文件，以及系统如何加载和执行它。
match: trim
~~~
