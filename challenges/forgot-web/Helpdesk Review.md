---
category: Linux Fundamentals
tags:
  - HTTP Host Header
  - Web Cache Poisoning
  - SSH
  - Credential Reuse
summary: Forgot Helpdesk 的账户恢复流程和管理员工单页面使用同一套支持门户；一次被错误缓存的管理响应可能越过访客与员工之间的权限边界。
level: medium
lab: forgot
---

Forgot Helpdesk 为员工提供密码恢复、工单跟踪和内部支持。请从公开支持门户开始，调查账户恢复邮件的生成方式，以及管理员查看工单时页面内容的缓存行为。

完成对支持门户的评估后，取得员工 Diego 的 SSH 访问权限，并提交其个人目录中的 `user.txt` 文件内容。

**访问地址：** `http://forgot.trytopwn.test/`

在 AttackBox 的 hosts 文件中将靶机 IP 映射到 `forgot.trytopwn.test`。

~~~quiz
title: 员工 Diego 的个人文件
kind: flag
prompt: |
  请提交 Diego 账户个人目录中 `user.txt` 文件保存的完整内容。
answer: "TTP{d76xr4m2k3uzddvj}"
match: trim
hint: |
  对比账户恢复链接使用的主机信息，以及管理员查看工单时返回的响应是否会被共享缓存保存。
~~~
