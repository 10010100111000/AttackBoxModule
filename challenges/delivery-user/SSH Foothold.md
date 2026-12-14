---
category: Linux Fundamentals
tags:
  - SSH
summary: 内部协作记录中可能保留着运维账户的工作线索。
level: medium
lab: delivery
---

Delivery 的运维人员需要维护邮件投递服务。请从分配的靶机初始状态开始，自行侦察公开业务与主机服务，调查客户支持系统和内部团队之间的联系，取得普通 Linux 用户的访问权限。题面不预先提供域名、端口清单、SSH 服务信息或内部主机名。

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
