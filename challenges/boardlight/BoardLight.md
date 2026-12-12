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
title: 取得 CRM 服务账户的 Flag
kind: flag
prompt: |
  在 Web 服务端获得应用服务账户权限，提交该权限范围的完整 Flag。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
~~~

~~~quiz
title: 取得普通 Linux 用户的 Flag
kind: flag
prompt: |
  从现有立足点深入调查，取得主机普通用户的身份并提交完整 Flag。
answer: "TTP{nlth7teztkal4ney}"
match: trim
~~~

~~~quiz
title: 取得系统管理员的 Flag
kind: flag
prompt: |
  在普通用户基础上审计主机权限边界，取得系统管理员权限并提交完整 Flag。
answer: "TTP{g5lz4un5hot7pp2y}"
match: trim
~~~
