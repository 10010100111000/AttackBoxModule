---
category: Linux Privilege Escalation
tags:
  - IDOR
  - PCAP Analysis
  - Credential Reuse
  - FTP
  - SSH
  - Capabilities
summary: 一台网络监控主机保存着历史流量和日常维护工具。一次普通的值班检查，可能会让你看到它不为访客准备的另一面。
level: hard
lab: cap
---

**交接便笺**

“仪表板可以正常抓包，文件也能下载。服务器上的其他东西应该不用管。”

这是前任管理员留给你的全部说明。

你接手的是一台用于网络监控的主机。没有额外账户，也没有操作手册。既然交接只留下这么一句话，那就从头了解这台机器吧。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 获取 Nathan 的 User Flag
kind: flag
prompt: |
  取得 Nathan 用户的完整 User Flag 并提交。
answer: "TTP{ocg7a5dd5zdd7hnq}"
match: trim
hint: |
  留意历史网络快照的归属与实际可访问范围，并检查其中记录的通信内容。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标主机 root 权限，并提交完整 Root Flag。
answer: "TTP{ki5nhkgxjbsvxm7m}"
match: trim
hint: |
  检查当前账户能够影响的本地程序，以及这些程序在系统中获得的额外权限。
~~~
