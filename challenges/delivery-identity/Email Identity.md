---
category: Web Security
tags:
  - Business Logic
summary: 客服工单与团队协作平台共享着一套邮件身份体系。
level: medium
lab: delivery
---

Delivery 通过客户支持系统接收访客请求，内部团队则使用协作平台处理日常事务。请从公开业务入口开始，检查客户身份与邮件验证流程之间的信任关系，最终取得该业务阶段的访问标记。

**访问入口：** `http://<靶机 IP>:80/`。公开主页可直接通过 IP 访问，无需预先配置 hosts。请从主页提供的服务链接发现后续业务入口；如果访问时需要名称解析，再将实际发现的主机名映射到同一靶机 IP。

~~~quiz
title: 内部团队的访问标记
kind: flag
prompt: |
  请提交通过邮件身份验证流程取得的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
hint: |
  观察访客提交请求后，系统如何处理与请求关联的邮件身份，并确认内部协作账户如何验证该身份。
match: trim
~~~
