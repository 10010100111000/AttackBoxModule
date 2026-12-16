---
category: Linux Fundamentals
tags:
  - SSH
summary: 内部协作记录中可能保留着运维账户的工作线索。
level: medium
lab: delivery
---

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。先从客户支持系统与内部团队的邮件身份验证流程开始，发现内部协作线索，再通过公开 SSH 服务取得普通 Linux 用户访问权限。

**初始访问入口：** `http://<靶机 IP>:80/`。Nginx 的默认虚拟主机直接提供公开主页，无需预先配置 hosts。请从主页链接发现 HelpDesk 与 Team Workspace；后续若访问独立虚拟主机或服务需要名称解析，再将实际发现的主机名映射到同一靶机 IP。SSH 服务位于 TCP 22。

~~~quiz
title: 获取普通用户的 Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{p3c7n5b2x4k6m7qd}"
match: trim
~~~
