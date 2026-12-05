---
category: Linux Privilege Escalation
tags:
  - Cypher Injection
  - Command Injection
  - Sudo
summary: 一个获准执行的安全扫描工具，可能拥有超出预期的主机权限。
level: medium
lab: cypher
---

从 Graph ASM 的公开入口开始完成评估。进入工作区后，继续检查后端服务、普通用户账户及其可用的管理工具，确认这些组件之间是否存在可以跨越的权限边界。

完成从 Web 工作区到系统管理员的整个过程，依次提交三个阶段的 Flag。

**访问入口：** http://<靶机IP>/

~~~quiz
title: 获取 Graph ASM 工作区的 Flag
kind: flag
prompt: |
  提交登录后 Graph ASM 工作区中显示的完整 Flag。
answer: "TTP{l0g1n_byp4ss_w0rk5}"
match: trim
~~~

~~~quiz
title: 获取普通 Linux 用户的 Flag
kind: flag
prompt: |
  提交普通 Linux 用户账户持有的完整 Flag。
answer: "TTP{h1st0ry_h4s_s3cr3ts}"
match: trim
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统管理员权限范围内的完整 Flag。
answer: "TTP{b0t5_c4n_b3_r00t}"
match: trim
~~~
