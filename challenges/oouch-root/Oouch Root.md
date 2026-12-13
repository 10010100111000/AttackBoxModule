---
category: Linux Privilege Escalation
tags:
  - CSRF
  - OAuth
  - SSH
  - Command Injection
summary: 从社区门户取得初始访问后，继续审计应用进程、进程间通信和本机特权服务之间的信任边界。
level: hard
lab: oouch
---

# Oouch Root

Oouch 将成员门户、身份授权服务和主机管理功能部署在同一目标环境中。前两个阶段的访问权限并不意味着已经掌握了整台主机。

从公开服务开始，逐步建立用户访问，再调查应用服务与本机管理组件之间的调用关系，最终取得目标环境的最高权限。

公开服务包括 FTP（21/tcp）、Consumer（5000/tcp）、Authorization（8000/tcp）和 SSH（22/tcp）。两个 Web 应用分别通过靶机 IP 与对应端口访问。

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: 获取 SSH 用户目录中的 Flag
kind: flag
prompt: |
  使用获得的正常 SSH 用户访问权限，提交该用户目录中的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~

~~~quiz
title: 获取目标系统最高权限区域的 Flag
kind: flag
prompt: |
  在目标环境中取得最高权限后，提交对应的完整 Flag。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
~~~
