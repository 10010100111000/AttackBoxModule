---
summary: 从 Dog Blog 的普通 Linux 用户权限出发，调查本机授权配置并获取 Root Flag。
level: easy
lab: dog
---

# Site Maintenance

## 前置条件

你已在 Dog 靶机上取得普通 Linux 用户权限。请继续从真实系统账户和本机管理工具的权限关系入手。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{sfb7bixnizrr7xl2}"
match: trim
hint: 调查用户被允许以更高权限启动的已有程序。
~~~
