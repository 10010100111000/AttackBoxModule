---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 普通用户获准参与远程维护，其操作是否始终保持在授权范围内？
level: medium
lab: forge
---

Forge 允许值班人员远程处理日常维护请求。请核对维护授权是否仅覆盖日常职责，提交系统管理员的 Flag。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 比较维护功能在正常和异常情况下的处理行为。
~~~
