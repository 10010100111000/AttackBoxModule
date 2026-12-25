---
category: Linux Privilege Escalation
tags:
  - Web Security
  - SQL Injection
  - PHP Code Injection
  - Credential Reuse
  - SSH
  - Backup and Restore
summary: 一家网络运维公司委托你检查对外业务门户与监控平台。多个系统共用一台主机，谁也说不清彼此的安全边界。
level: medium
lab: monitorsthree
---

MonitorsThree 负责客户的网络监控与维护。最近一次例行安全检查发现，这台服务器上的服务比运维记录里写的多得多。

请从目标提供的公开服务独立开展调查，逐步确认业务平台、普通用户和主机最高权限之间的边界。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  找到业务门户后台保存的完整 Web Flag。
answer: "TTP{monitorsweb4h2qx}"
match: trim
hint: |
  从公开网站和账户恢复功能入手，观察数据库查询结果如何影响页面提示。
~~~

~~~quiz
title: Marcus User Flag
kind: flag
prompt: |
  取得 marcus 用户主目录中的完整 User Flag。
answer: "TTP{mtruserh4k2v7qea}"
match: trim
hint: |
  检查站点的其他虚拟主机。获得 Web 服务进程的访问能力后，核对应用配置、数据库账户和主机账户之间的关系。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得目标主机 root 权限，并提交完整 Root Flag。
answer: "TTP{mtrrootf2q5vz7nb}"
match: trim
hint: |
  从普通用户权限检查本机运行的服务和备份配置，确认备份程序可以访问哪些目录。
~~~
