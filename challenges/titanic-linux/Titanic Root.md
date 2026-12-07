---
category: Linux Privilege Escalation
tags:
  - Path Traversal
  - Password Cracking
  - Credential Reuse
  - SSH
  - Cron
  - Shared Library Hijacking
summary: 开发团队的预订与图像处理系统，隐藏着从公开业务到系统最高权限的多层信任边界。
level: easy
lab: titanic
---

Titanic Ocean Lines 的开发环境包含预订服务、代码托管平台、远程维护账户，以及一项定期执行的图像元数据任务。请从公开业务开始，逐步验证数据访问、开发者身份和本机高权限任务之间的信任关系，完成整条攻击路径。

**访问入口：** http://titanic.htb/

~~~quiz
title: 获取预订运营档案的 Flag
kind: flag
prompt: |
  找到并读取内部预订运营档案，提交其中完整的对账 Flag。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 获取私有运维仓库的 Flag
kind: flag
prompt: |
  完成开发者身份验证并访问受保护的运维资料，提交其中完整的 Flag。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~

~~~quiz
title: 获取 Developer 账户的 Flag
kind: flag
prompt: |
  完成 Developer 账户的远程登录，提交该账户的完整 Flag。
answer: "TTP{m6q2r7v4k3p5t2a6}"
match: trim
~~~

~~~quiz
title: 获取目标系统 Root Flag
kind: flag
prompt: |
  提交通过目标系统最高权限访问取得的完整 Root Flag。
answer: "TTP{z5b3n7w2c4f6h2k5}"
match: trim
~~~
