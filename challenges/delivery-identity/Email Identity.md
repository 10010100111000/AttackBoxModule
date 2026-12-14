---
category: Web Security
tags:
  - Business Logic
summary: 客服工单与团队协作平台共享着一套邮件身份体系。
level: medium
lab: delivery
---

Delivery 的客户支持团队通过 HelpDesk 接收访客请求，员工则使用独立的 Team Workspace 进行协作。请从公开服务开始，检查两个系统如何处理客户身份与邮件验证，并取得内部团队保存的第一枚 Flag。

**访问入口：** `http://<靶机IP>:80/`。从公开门户开始，沿着页面中的正常业务导航进入客户 HelpDesk 和 Team Workspace。若页面链接使用训练域名，请根据实际发现的主机名自行配置本地解析；题面不预先公布内部业务主机名或其他服务端口。

> 本题的 Web Flag 是 TryToPwn 教学扩展，不属于原始 HTB Delivery 的 User / Root Flag 集合；它用于单独标记邮件身份信任边界的 Web 学习目标。

~~~quiz
title: 获取内部团队的 Flag
kind: flag
prompt: |
  提交 Delivery 内部团队消息中保存的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~
