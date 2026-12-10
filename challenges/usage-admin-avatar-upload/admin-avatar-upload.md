---
category: Web Security
tags:
  - File Upload
summary: 管理后台提供账户资料设置功能。检查个人资料更新流程与服务器文件处理之间的安全边界。
level: medium
lab: usage
---

Daily Blogs 为站点管理人员提供独立的账户管理界面。管理员可以维护自己的账户资料。

**前置条件**

本题从已取得的管理后台有效会话开始。请先从公开站点完成必要的账户与入口调查，取得管理后台访问权限；本题不会预先提供管理员会话。

**访问准备**

公开 Web 服务开放在 TCP 80。将目标 IP 添加到本机 hosts 文件：

```text
<TARGET_IP> usage.trytopwn.test
```

不要预先添加未发现的子域名。管理界面的实际入口需要通过对目标站点的正常枚举确定。

**任务**

检查管理后台的账户资料功能，评估文件处理行为，并提交 Web 应用运行账户持有的完整 Flag。

```quiz
title: Admin Avatar Upload
kind: flag
prompt: |
  提交 Web 应用运行账户持有的完整 Flag。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```
