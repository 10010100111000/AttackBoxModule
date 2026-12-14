---
category: Web Security
tags:
  - Business Logic
summary: 客服工单与团队协作平台共享着一套邮件身份体系。
level: medium
lab: delivery
---

Delivery 的客户支持团队通过 HelpDesk 接收访客请求，员工则使用独立的 Team Workspace 进行协作。请从公开服务开始，检查两个系统如何处理客户身份与邮件验证，并取得内部团队保存的第一枚 Flag。

**访问入口：**
- 公开门户：`http://delivery.trytopwn.test/`
- 客户 HelpDesk：`http://helpdesk.delivery.trytopwn.test/`
- Team Workspace：`http://delivery.trytopwn.test:8065/`

在 AttackBox 的 hosts 文件中添加目标映射：

```text
TARGET_IP delivery.trytopwn.test helpdesk.delivery.trytopwn.test
```

将 `TARGET_IP` 替换为当前靶机实例的 IP。以上 Web 地址均已直接给出，不需要通过端口扫描发现。

> 本题的 Web Flag 是 TryToPwn 教学扩展，不属于原始 HTB Delivery 的 User / Root Flag 集合；它用于单独标记邮件身份信任边界的 Web 学习目标。

~~~quiz
title: 获取内部团队的 Flag
kind: flag
prompt: |
  提交 Delivery 内部团队消息中保存的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~
