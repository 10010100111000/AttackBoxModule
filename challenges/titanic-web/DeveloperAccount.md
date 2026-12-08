---
category: Linux Fundamentals
tags:
  - Path Traversal
  - Password Cracking
  - Credential Reuse
  - SSH
summary: A development account's access review remains incomplete.
level: easy
lab: titanic
---

Titanic Ocean Lines 的预订服务与工程团队的工作空间共享着部分运营资料。请从公开业务开始，检查应用数据与开发账户之间的信任边界，并完成开发账户阶段的验证。

**访问入口：** http://titanic.trytopwn.test/

~~~quiz
title: 获取预订运营档案的 Flag
kind: flag
prompt: |
  提交预订运营档案阶段的完整 Flag。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 获取私有运维仓库的 Flag
kind: flag
prompt: |
  提交受保护工程资料阶段的完整 Flag。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~

~~~quiz
title: 获取 Developer 账户的 Flag
kind: flag
prompt: |
  提交开发账户阶段的完整 User Flag。
answer: "TTP{m6q2r7v4k3p5t2a6}"
match: trim
~~~
