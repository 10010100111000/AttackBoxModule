---
category: Linux Privilege Escalation
tags:
  - Cypher Injection
  - Command Injection
  - Sudo
summary: 从 Graph ASM 的公开入口开始，逐步评估应用、服务与主机之间的信任边界。
level: medium
lab: cypher
---

Graph ASM 将外部资产与服务关系汇总到一个图工作区中。作为受托进行安全评估的人员，你需要从公开入口开始，检查应用身份验证、后端服务以及主机权限配置。

完成整条评估路径，依次提交工作区、普通用户和系统管理员阶段的 Flag。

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
