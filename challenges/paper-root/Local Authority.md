---
category: Linux Privilege Escalation
tags:
  - Polkit
  - Race Conditions
level: easy
lab: paper
summary: "公司内部服务被列入安全审查。请确认普通员工身份是否能够突破主机的管理权限边界。"
---

# Local Authority

Paper 的员工门户与内部协作服务近期被列入安全审查。公司希望确认普通员工身份是否能够越过主机既定的本地管理权限边界。

请从分配实例的公开服务开始，完成整台主机的安全评估，并提交 User 与 Root 两个阶段的证明。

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
