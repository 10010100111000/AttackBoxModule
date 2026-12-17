---
category: Linux Privilege Escalation
tags:
  - Business Logic
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 客户支持与团队协作平台保存的身份数据可能跨越应用与主机的权限边界。
level: medium
lab: delivery
---

Delivery 为客户支持与团队协作提供服务。请从目标初始状态开始，独立完成必要的侦察与利用，最终取得目标主机 root 权限。

~~~quiz
title: 内部团队的访问标记
kind: flag
prompt: |
  请提交通过邮件身份验证流程取得的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
hint: |
  观察客户支持请求与内部协作账户之间的邮件身份信任关系。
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

~~~quiz
title: root 用户的访问标记
kind: flag
prompt: |
  请提交目标主机最高权限下取得的完整 Flag。
answer: "TTP{r4t6w2j7c5n3q7ps}"
hint: |
  检查应用保存的身份验证数据及其与主机账户之间的关系，确认是否存在跨边界的凭据复用。
match: trim
~~~
