---
category: Linux Fundamentals
tags:
  - SSH
summary: 客户支持与团队协作服务中的运维资料可能关联着主机账户身份。
level: medium
lab: delivery
---

Delivery 提供客户支持和团队协作服务。请从目标初始状态开始，独立完成必要调查与利用，最终取得目标主机上的普通用户权限。

~~~quiz
title: 内部团队的访问标记
kind: flag
prompt: |
  请提交通过邮件身份验证流程取得的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
hint: |
  从客户支持与团队协作业务入手，确认邮件身份信息如何影响内部账户的访问。
match: trim
~~~

~~~quiz
title: 普通用户的访问标记
kind: flag
prompt: |
  请提交目标主机普通用户权限下取得的完整 Flag。
answer: "TTP{p3c7n5b2x4k6m7qd}"
hint: |
  检查内部协作流程中公开的运维资料，确认其中的身份信息是否适用于主机账户登录。
match: trim
~~~
