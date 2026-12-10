---
category: Linux Privilege Escalation
tags:
  - Polkit
  - Race Conditions
level: easy
lab: paper
summary: "已有普通用户账户。请继续检查主机上的本地授权服务与管理权限边界。"
---

# Local Authority

你已经取得 Paper 主机上的普通用户账户。系统维护团队要求进一步复核本地授权服务，确认普通用户是否能够越过既定的管理权限边界。

从已有的用户立足点开始，完成主机安全审查，并提交两个阶段的证明。

**目标：** 已分配的 Paper Lab 实例

~~~quiz
title: 获取 Paper 主机用户阶段的 Flag
kind: flag
prompt: |
  提交 Paper 主机 User 阶段对应的完整 Flag。
answer: "TTP{paper_chat_archive_7c4e9b2a}"
match: trim
~~~

~~~quiz
title: 获取 Paper 主机 Root 阶段的 Flag
kind: flag
prompt: |
  提交 Paper 主机 Root 阶段对应的完整 Flag。
answer: "TTP{paper_polkit_root_91d3a6c8}"
match: trim
~~~
