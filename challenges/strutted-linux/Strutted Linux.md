---
category: Linux Privilege Escalation
tags:
  - Sudo
  - SSH
  - Linux Privesc
summary: 从公开 Web 入口开始，完成主机访问并审查本地权限边界，取得 Root Flag。
level: medium
lab: strutted
---

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。从公开 Web 入口开始，完成必要的服务调查、应用利用和凭据发现，建立普通 Linux 账户访问后，再审查本地授权与管理程序，取得 Root Flag。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 取得 Strutted 系统管理员的 Flag
kind: flag
prompt: |
  在普通用户立足点上完成本地权限审计，提交系统管理员权限范围内的完整 Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
~~~

~~~quiz
title: 取得 Strutted Root Flag
kind: flag
prompt: |
  取得该主机的 root 权限，并提交 root 权限范围内的完整 Flag。
answer: "TTP{n4v6s2h5k7c3p6rd}"
match: trim
~~~
