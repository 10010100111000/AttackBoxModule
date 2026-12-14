---
category: Linux Privilege Escalation
tags:
  - Sudo
  - SSH
  - Linux Privesc
summary: A working foothold is only the beginning. Review the local privilege boundary and establish what the system permits.
level: medium
lab: strutted
---

Start from the assigned target's initial state and independently discover the public image-hosting service and exposed host services. Follow the genuine Struts file-upload vulnerability and the application credential path to obtain the ordinary Linux account, then review the account's permitted administrative operations and determine whether they are safely constrained. The Challenge does not provide hostnames, port inventory, SSH details or an existing shell.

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
