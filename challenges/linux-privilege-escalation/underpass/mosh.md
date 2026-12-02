---
summary: 调查普通用户的本地权限配置并取得 Linux 管理员权限。
level: easy
lab: underpass
---

# Underpass — Linux 权限审计

你已经拥有目标主机的普通用户访问权限。请调查系统配置及用户授权，识别能够提升权限的入口。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  在同一台目标主机中，从普通用户权限出发取得 root 权限，提交 Root Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: 从 sudo 的允许命令入手，研究被授权程序的工作模式与网络行为。
~~~
