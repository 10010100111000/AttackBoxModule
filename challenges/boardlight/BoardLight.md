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

**访问入口：** `http://<靶机IP>:80/`。从全新靶机实例开始，不依赖其他 Challenge 的 Flag、会话或主机权限。先自行调查公开网站，再发现并访问 CRM 虚拟主机；后续需要访问其他域名时，将其映射到同一靶机 IP。

本题只提交 Root Flag。请从公开入口独立完成 Web 访问、凭据发现和 SSH 普通用户登录，再审计本机权限并取得 Root。

~~~quiz
title: 取得系统管理员的 Flag
kind: flag
prompt: |
  在普通用户基础上审计主机权限边界，取得系统管理员权限并提交完整 Flag。
answer: "TTP{g5lz4un5hot7pp2y}"
match: trim
~~~
