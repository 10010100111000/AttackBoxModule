---
category: Linux Privilege Escalation
tags:
  - Virtual Host
  - Code Injection
  - Credential Reuse
  - SSH
  - SUID
summary: BoardLight 委托你核对客户管理系统、员工账户和系统管理权限。
level: easy
lab: boardlight
---

BoardLight 通过官网介绍咨询业务，由客户管理系统跟进客户需求。网站运营和主机维护由不同人员负责。

请分别提交客户管理服务、普通系统用户和系统管理员的 Flag。

~~~quiz
title: 客户管理系统的运行账户
kind: flag
prompt: |
  请提交运行 BoardLight 客户管理系统的服务账户持有的完整 Flag。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
~~~

~~~quiz
title: BoardLight 主机用户
kind: flag
prompt: |
  请提交 BoardLight 主机上普通用户持有的完整 Flag。此项与 CRM 服务账户分开判定。
answer: "TTP{nlth7teztkal4ney}"
match: trim
~~~

~~~quiz
title: BoardLight 系统管理员
kind: flag
prompt: |
  请提交负责管理 BoardLight 服务器的系统管理员持有的完整 Flag。
answer: "TTP{g5lz4un5hot7pp2y}"
match: trim
~~~
