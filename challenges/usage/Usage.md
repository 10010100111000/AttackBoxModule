---
category: Linux Privilege Escalation
tags:
  - SQLi
  - File Upload
  - Sudo
summary: 一家日常博客平台开放文章与账户服务，站点还提供受限的管理功能。请评估公开业务与主机维护流程之间的安全边界。
level: hard
lab: usage
---

Daily Blogs 为读者提供文章阅读和账户服务，由维护人员管理服务器。请核对应用运行账户和主机管理员的权限，分别提交 User Flag 和 Root Flag。

```quiz
title: Web foothold (User Flag)
kind: flag
prompt: |
  从 Daily Blogs 的公开业务开始调查，取得 Web 应用运行账户的权限，并提交该账户持有的完整 Flag。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```

```quiz
title: System privilege (Root Flag)
kind: flag
prompt: |
  继续调查主机上的维护任务与权限配置，取得系统最高权限并提交对应的完整 Flag。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
```
