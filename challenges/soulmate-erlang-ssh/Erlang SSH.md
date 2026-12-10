---
category: Linux Privilege Escalation
tags:
  - SSH
summary: "普通用户的主机访问已经建立，系统服务之间是否仍保持独立的权限边界？"
level: medium
lab: soulmate
---

本题接续 Soulmate 的主机普通用户阶段。请审查主机上的服务及其访问条件，验证普通用户与系统管理员之间的权限边界。

本阶段可以复用同一靶机前序练习的普通用户访问。提交系统管理员阶段的 Flag。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{5nvwfhwqc2yebnnu}"
match: trim
hint: 区分不同服务的运行身份与授权方式。
~~~
