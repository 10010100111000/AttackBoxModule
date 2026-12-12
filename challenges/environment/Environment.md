---
category: Linux Privilege Escalation
tags:
  - Credential Access
  - Sudo
summary: 对 Environment 的安全评估从公开业务开始，并逐步检查应用与主机之间的权限边界。
level: medium
lab: environment
---

Environment 的公开网站介绍环保项目，会员可以在站内维护自己的资料。团队希望确认，网站管理权限与主机权限是否分开。

请分别提交 Web、User 和 Root Flag。

```quiz
title: Web Foothold
kind: flag
prompt: |
  提交公开应用阶段对应的完整 Flag。
answer: "TTP{r7m2k7q4v6x3p5az}"
match: trim
hint: 先熟悉公开页面与账户功能，再比较登录前后可见内容的变化。
```

```quiz
title: SSH User
kind: flag
prompt: |
  提交目标主机普通用户阶段对应的完整 Flag。
answer: "TTP{m5q2x7v7k4p6r3az}"
match: trim
hint: 从已经取得的应用访问继续向主机侧调查，留意应用运行环境与本地账户之间可能存在的联系。
```

```quiz
title: Root
kind: flag
prompt: |
  提交目标主机系统管理员阶段对应的完整 Flag。
answer: "TTP{p4x7m2q7v5k3r6az}"
match: trim
hint: 以普通用户身份检查系统授权和维护任务，关注程序执行时实际继承的权限与环境。
```
