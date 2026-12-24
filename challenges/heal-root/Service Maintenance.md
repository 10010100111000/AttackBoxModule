---
category: Linux Privilege Escalation
tags:
  - Consul
  - SUID
  - SSH
  - Path Traversal
  - Password Cracking
  - Credential Reuse
summary: 检查本机维护服务的权限边界，判断普通账户能否影响系统级操作。
level: medium
lab: heal
---

Heal 的维护工作依赖一套常驻的后台服务。它负责照看主机上的日常运行状态，维护人员则很少过问它究竟被允许做些什么。查清这套维护机制的权限边界，看看普通用户能否借它完成本不该拥有的操作，最终取得系统的 root 权限。

~~~quiz
title: 应用服务端执行权限
kind: flag
prompt: |
  提交在应用服务端取得执行权限后读取到的完整 Flag。
answer: "TTP{m7q2v5k3n6x4p2ra}"
match: trim
~~~

~~~quiz
title: 普通用户的个人目录
kind: flag
prompt: |
  提交通过 SSH 登录目标普通账户后，从其个人目录中取得的完整 Flag。
answer: "TTP{c4n7p2w5r6x3m7qa}"
match: trim
~~~

~~~quiz
title: 系统级权限边界
kind: flag
prompt: |
  提交取得 Root 权限后，从受保护的系统区域中取得的完整 Flag。
hint: 本地服务的管理接口值得单独检查。确认它是否要求身份验证，并留意服务检查任务实际以什么身份执行。
answer: "TTP{z6h3k5m2v7q4p6bc}"
match: trim
~~~
