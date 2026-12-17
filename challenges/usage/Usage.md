---
category: Linux Privilege Escalation
tags:
  - SQLi
  - Password Cracking
  - File Upload
  - Credential Reuse
  - SSH
  - Sudo
summary: 一家日常博客平台开放文章与账户服务，站点还提供受限的管理功能。请评估公开业务与主机维护流程之间的安全边界。
level: hard
lab: usage
---

Daily Blogs 是一个提供公开文章与用户账户服务的网站。访客可以浏览文章、注册账户并使用账户恢复功能。站点还提供管理功能，但公开导航不会列出所有可访问入口。

请检查账户恢复、管理功能与主机维护流程之间的信任边界，确认公开业务中的输入如何影响账户身份，并调查维护账户能够执行的高权限操作。

**任务**

从目标业务和主机服务开始调查，取得应用运行账户的访问权限，再继续检查凭据复用与系统维护授权，最终取得 root 权限。

```quiz
title: Database Flag
kind: flag
prompt: |
  提交通过账户恢复功能取得的完整数据库 Flag。
hint: |
  对比已注册邮箱与不存在邮箱的正常恢复响应，观察输入条件是否会影响响应内容或时间。
answer: "TTP{e5m776ewghhlzoen}"
match: trim
```

```quiz
title: User Flag
kind: flag
prompt: |
  从 Daily Blogs 的公开业务开始调查，取得 Web 应用运行账户的权限，并提交该账户持有的完整 Flag。
hint: |
  账户恢复接口的响应可能泄露数据库查询结果。检查管理后台的账户认证和头像上传功能，确认上传内容最终由哪个服务账户执行。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```

```quiz
title: Root Flag
kind: flag
prompt: |
  从公开入口独立开始，完成应用 foothold、主机账户访问和维护权限审查，取得系统最高权限并提交对应的完整 Flag。
hint: |
  取得应用运行账户后，检查其 SSH 身份材料与 Monit 配置；继续核对维护账户的授权命令，以及归档工具处理文件名和参数的方式。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
```
