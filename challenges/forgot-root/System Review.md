---
category: Linux Privilege Escalation
tags:
  - Linux
  - Python
  - Machine Learning
summary: "支持工程师账户已可用。请继续复核主机上的安全审查工具与管理权限边界。"
level: medium
lab: forgot
---

# System Review

你已经获得 Forgot Helpdesk 的支持工程师账户。系统运维团队要求进一步审查主机上的内部安全工具，确认普通运维身份是否能够越过既定的管理权限边界。

从已有的支持工程师账户开始，完成主机安全审查，并提交 Root 阶段的证明。

**目标主机：** 已分配的 Forgot Lab 实例

~~~quiz
title: 获取 Forgot 主机用户阶段的 Flag
kind: flag
prompt: |
  建立支持工程师账户立足点，提交该用户阶段的完整 Flag。
answer: "TTP{d76xr4m2k3uzddvj}"
match: trim
~~~

~~~quiz
title: 获取 Forgot 主机 Root 阶段的 Flag
kind: flag
prompt: |
  提交 Forgot 主机 Root 阶段对应的完整 Flag。
answer: "TTP{3k0pe5iqnm8mxv1a}"
match: trim
~~~
