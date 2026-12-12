---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 核对 PreviousJS 基础设施维护任务的授权范围。
level: medium
lab: previous
---

PreviousJS 将部分基础设施维护工作交给开发人员。请检查这些任务的实际权限是否符合职责，提交系统管理员的 Flag。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  利用 Terraform 的权限边界获得 Root 权限，并提交 Root Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
~~~
