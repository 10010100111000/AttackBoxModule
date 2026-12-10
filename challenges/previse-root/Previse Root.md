---
category: Linux Privilege Escalation
tags:
  - Sudo
  - PATH Hijacking
summary: "你已获得 Previse 的普通支持账户。请继续审查主机上的备份任务及其权限边界。"
level: easy
lab: previse
---

# Previse Root

你已经获得 Previse 的普通支持账户。运维团队允许该账户执行一项系统维护操作，但要求确认该操作不会被用于突破主机权限边界。

从已有的支持账户开始，完成本机权限审查，并提交 Root 阶段的证明。

**目标主机：** 已分配的 Previse Lab 实例

~~~quiz
title: 获取 Previse 主机 Root 阶段的 Flag
kind: flag
prompt: |
  提交 Previse 主机 Root 阶段对应的完整 Flag。
answer: "TTP{previse_root_4p6r1s8d2h5w}"
match: trim
~~~
