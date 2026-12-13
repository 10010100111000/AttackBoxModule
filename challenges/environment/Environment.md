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
title: 环保网站的运行账户
kind: flag
prompt: |
  请提交运行会员网站的服务账户持有的完整 Web Flag。
answer: "TTP{r7m2k7q4v6x3p5az}"
match: trim
hint: 先熟悉公开页面与账户功能，再比较登录前后可见内容的变化。
```

```quiz
title: Environment 主机用户
kind: flag
prompt: |
  请提交 Environment 主机上普通用户持有的完整 User Flag。
answer: "TTP{m5q2x7v7k4p6r3az}"
match: trim
hint: 从已经取得的应用访问继续向主机侧调查，留意应用运行环境与本地账户之间可能存在的联系。
```

```quiz
title: Environment 系统管理员
kind: flag
prompt: |
  请提交 Environment 主机系统管理员持有的完整 Root Flag。
answer: "TTP{p4x7m2q7v5k3r6az}"
match: trim
hint: 以普通用户身份检查系统授权和维护任务，关注程序执行时实际继承的权限与环境。
```
