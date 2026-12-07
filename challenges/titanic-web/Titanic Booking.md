---
category: Web Security
tags:
  - Path Traversal
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 预订平台与开发团队的工作空间共享着一些不应公开的运营资料。
level: easy
lab: titanic
---

Titanic Ocean Lines 的预订服务负责保存乘客行程，开发团队则使用独立的代码托管服务维护应用和部署配置。请检查公开业务与内部开发资源之间的边界，完成运营档案、受保护的工程资料和开发账户三个阶段的验证。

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
