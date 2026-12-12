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
title: Root of Trust — User
kind: flag
prompt: |
  从网络快照 IDOR 开始，恢复 FTP 凭据并取得 Nathan 的用户级访问，提交 user Flag。
answer: "TTP{ocg7a5dd5zdd7hnq}"
match: trim
hint: 留意业务记录中的账户信息与不同服务身份之间的关系。
```

```quiz
title: Root of Trust — Root
kind: flag
prompt: |
  在取得 Nathan 的访问权限后，检查系统文件 capability，利用实际配置的 Python capability 完成权限提升并提交 root Flag。
answer: "TTP{ki5nhkgxjbsvxm7m}"
match: trim
hint: 比较程序实际获得的权限与当前账户的日常职责。
```
