---
summary: 从普通用户权限出发，审计 sudo 授权并获取独立 Root Flag。
level: medium
lab: down
---

# Privilege Audit

## 场景

你已通过主机上的真实凭据完成普通用户登录，接下来需要检查该账户被赋予的系统管理权限。

## 任务

以当前普通用户身份调查本地 sudo 规则，取得 root 权限并提交 Root Flag。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  通过目标上的真实 sudo 授权获得 root 权限，提交 Root Flag。
answer: "TTP{kf6rorl2vavezogv}"
match: trim
hint: 先用当前账户检查 sudo 权限及其认证要求。
~~~
