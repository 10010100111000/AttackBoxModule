---
category: Linux Privilege Escalation
tags:
  - Credential Access
  - Sudo
summary: "公益网站既要发布倡议，也要维护会员服务。"
level: medium
lab: environment
---

# 会员服务运维

环保组织在官网介绍近期倡议。访客可以订阅消息，会员则有自己的登录入口。

```quiz
title: 网站服务账户
kind: flag
prompt: |
  提交运行公益网站的服务账户的完整 Flag。
answer: "TTP{r7m2k7q4v6x3p5az}"
match: trim
hint: 先熟悉公开页面与账户功能，再比较登录前后可见内容的变化。
```

```quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{m5q2x7v7k4p6r3az}"
match: trim
hint: 从已经取得的应用访问继续向主机侧调查，留意应用运行环境与本地账户之间可能存在的联系。
```

```quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{p4x7m2q7v5k3r6az}"
match: trim
hint: 以普通用户身份检查系统授权和维护任务，关注程序执行时实际继承的权限与环境。
```
