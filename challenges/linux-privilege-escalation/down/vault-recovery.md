---
summary: 从 Web 初始立足点继续调查主机信息、账户凭据与 sudo 权限。
level: medium
lab: down
---

# Vault Recovery

## 场景

你已经通过 Web 服务获得了初始立足点。目标主机上还有普通用户和 SSH 服务。

## 任务

基于主机中现有的真实服务及配置，获取 root 权限，并提交 Root Flag。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  从应用用户权限出发，调查本地凭据及系统授权，获得 Root Flag。
answer: "TTP{a4ps7u2ql6evx3nr}"
match: trim
hint: 留意其他用户目录中可读取但未必是明文的凭据文件。
~~~
