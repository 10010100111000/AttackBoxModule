---
summary: 调查普通用户的本地权限配置并取得 Linux 管理员权限。
level: easy
lab: underpass
---

# Underpass — Linux 权限审计

本题复用 Underpass 综合题所在的同一台 Linux 主机。以前一阶段自行获得的普通用户访问权限为起点，调查本地授权和程序行为，寻找有效的管理员权限提升途径；不会额外提供新的登录凭据或第二个实例。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  在同一台目标主机中，从普通用户权限出发取得 root 权限，读取 `/root/root.txt` 并提交 Root Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: 从 sudo 的允许命令入手，研究被授权程序的工作模式与网络行为。
~~~
