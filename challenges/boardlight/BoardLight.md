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

BoardLight 的官网提供安全服务介绍和咨询功能。你接受委托，从靶机的初始状态开始，自行侦察其对外服务、识别可访问的业务入口，并逐步评估应用与主机的权限边界，最终取得普通用户和系统管理员权限。

**起点：** 当前分配给你的靶机。请自行进行服务与应用侦察；题目不预先提供域名、端口清单或内部业务入口。实验环境使用隔离网络，不提供公共 DNS 解析。发现需要域名访问的服务后，再自行配置本地解析。不要使用第三方靶场的原始域名。

三个阶段共用**同一台机器**，不需要重新启动不同镜像。请按实际攻击路径逐步取得各阶段 Flag。

~~~quiz
title: 取得 Web 服务账户的 Flag
kind: flag
prompt: |
  取得 Web 服务端代码执行能力后，读取 Web 服务账户权限范围内的 Flag，并提交完整内容。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
~~~

~~~quiz
title: 取得普通 Linux 用户的 Flag
kind: flag
prompt: |
  从 Web 服务账户的立足点继续调查，取得主机普通用户的身份并提交完整 Flag。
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
