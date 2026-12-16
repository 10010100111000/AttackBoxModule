---
category: Web Security
tags:
  - Business Logic
summary: 客服工单与团队协作平台共享着一套邮件身份体系。
level: medium
lab: delivery
---

Delivery 的客户支持团队通过 HelpDesk 接收访客请求，员工则使用独立的 Team Workspace 进行协作。请从公开服务开始，检查两个系统如何处理客户身份与邮件验证，并取得内部团队保存的第一枚 Flag。

**初始访问入口：** `http://<靶机 IP>:80/`。Nginx 的默认虚拟主机直接提供公开主页，无需预先配置 hosts。请从主页提供的服务链接发现后续 HelpDesk 与 Team Workspace 入口；如果访问时需要名称解析，再将实际发现的主机名映射到同一靶机 IP。

> 本题的 Web Flag 是 TryToPwn 教学扩展，不属于原始 HTB Delivery 的 User / Root Flag 集合；它用于单独标记邮件身份信任边界的 Web 学习目标。

~~~quiz
title: 获取内部团队的 Flag
kind: flag
prompt: |
  提交 Delivery 内部团队消息中保存的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~
