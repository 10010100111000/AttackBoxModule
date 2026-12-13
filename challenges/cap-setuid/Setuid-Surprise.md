---
category: Linux Privilege Escalation
tags:
  - IDOR
  - Capabilities
summary: 网络快照由运维人员保管。请核对普通用户与管理员各自的访问范围。
level: hard
lab: cap
---

Cap 的运维团队会保存网络快照，供值班人员回查故障。团队想知道这些记录会对主机账户安全产生什么影响。

请分别提交普通用户的 User Flag 和系统管理员的 Root Flag。

```quiz
title: 网络快照服务器的普通用户
kind: flag
prompt: |
  请提交 Cap 主机上普通用户持有的完整 User Flag。
answer: "TTP{ocg7a5dd5zdd7hnq}"
match: trim
hint: 留意业务记录中的账户信息与不同服务身份之间的关系。
```

```quiz
title: 网络快照服务器的管理员
kind: flag
prompt: |
  请提交 Cap 主机系统管理员持有的完整 Root Flag。
answer: "TTP{ki5nhkgxjbsvxm7m}"
match: trim
hint: 比较程序实际获得的权限与当前账户的日常职责。
```
