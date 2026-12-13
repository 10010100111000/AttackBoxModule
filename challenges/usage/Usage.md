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
title: 博客应用的运行账户
kind: flag
prompt: |
  请提交运行 Daily Blogs 网站的服务账户持有的完整 User Flag。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```

```quiz
title: 博客主机的系统管理员
kind: flag
prompt: |
  请提交 Daily Blogs 主机系统管理员持有的完整 Root Flag。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
```
