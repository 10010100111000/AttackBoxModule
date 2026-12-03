---
category: Linux Privilege Escalation
tags:
  - Virtual Host
  - CMS
  - Code Injection
  - Credential Reuse
  - SSH
  - SUID
  - Linux Privesc
summary: 公司的宣传页只是门面。更深入的调查将逐步带你从企业业务系统走进 Linux 主机内部。
level: easy
lab: boardlight
---

# BoardLight

BoardLight 的官网提供安全服务介绍和咨询功能。你接受委托，从其公开服务开始检查应用安全与主机权限边界，最终评估普通用户与系统管理权限之间的隔离程度。

**起点：** `http://boardlight.trytopwn.test/`。将此域名映射到当前靶机 IP；实验环境不提供公共 DNS。需要访问后来发现的其他业务域名时，也请在本地 `hosts` 中添加解析。不要使用第三方靶场的原始域名。

提交每个阶段的 Flag。三个阶段共用**同一台机器**，不需要重新启动不同镜像。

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
