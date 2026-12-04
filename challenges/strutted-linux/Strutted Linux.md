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

You have already obtained an ordinary account on the Strutted host. Continue the local security assessment and determine whether the account's permitted administrative operations are safely constrained.

**Access:** SSH to the same target used by the Strutted Web challenge. Use the ordinary account you recovered during that stage.

~~~quiz
title: 取得 Strutted 系统管理员的 Flag
kind: flag
prompt: |
  在普通用户立足点上完成本地权限审计，提交系统管理员权限范围内的完整 Flag。
answer: "TTP{m2q7r5c4d6p3t9ab}"
match: trim
~~~

~~~quiz
title: 取得 Strutted Root Flag
kind: flag
prompt: |
  取得该主机的 root 权限，并提交 root 权限范围内的完整 Flag。
answer: "TTP{n4v6s2h5k7c3p9rd}"
match: trim
~~~
