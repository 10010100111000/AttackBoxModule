---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
summary: 一条看似普通的协作账户配置，可能连接着应用数据库与主机身份。
level: medium
lab: delivery
---

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。从公开客户支持门户开始，独立完成工单邮件身份验证、内部协作账户注册、SSH 凭据发现和普通用户登录，再检查本地应用配置、身份数据与系统账户之间的关系，完成 Root 权限验证。

**初始访问入口：** `http://<靶机 IP>:80/`。Nginx 的默认虚拟主机直接提供公开主页，无需预先配置 hosts。请从主页链接发现 HelpDesk 与 Team Workspace；后续若访问独立虚拟主机或服务需要名称解析，再将实际发现的主机名映射到同一靶机 IP。SSH 服务位于 TCP 22。

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交目标 Linux Root 账户主目录中的完整 Flag。
answer: "TTP{r4t6w2j7c5n3q7ps}"
match: trim
~~~
