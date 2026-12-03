---
category: Linux Fundamentals
tags:
  - SSH
summary: 内部协作记录中可能保留着运维账户的工作线索。
level: medium
lab: delivery
---

Delivery 的运维人员需要通过 SSH 维护邮件投递服务。你已经了解客户支持系统与内部团队之间的联系，请继续调查主机公开的服务和运维线索，取得普通 Linux 用户的访问权限。

**访问入口：** `http://delivery.trytopwn.test/`

在 AttackBox 的 hosts 文件中添加目标映射：

```text
TARGET_IP delivery.trytopwn.test helpdesk.delivery.trytopwn.test
```

SSH 服务位于 TCP 22。

~~~quiz
title: 获取运维账户的 Flag
kind: flag
prompt: |
  提交普通 Linux 运维账户主目录中的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~

~~~quiz
title: 获取普通用户的 Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{p3c7n5b2x4k6m7qd}"
match: trim
~~~
