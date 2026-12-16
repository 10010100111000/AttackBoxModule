---
summary: "普通用户能够参与系统维护，这些日常职责是否授予了超出预期的权限？"
level: hard
category: Linux Privilege Escalation
tags:
  - Fail2ban
  - Sudo
  - Service Configuration
  - Linux Privilege Escalation
lab: trick
---

运维团队发现一项自动化服务在处理异常连接时，可能拥有超出预期的系统权限。你接手这台主机，负责查清维护流程是否安全。\n\n```quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{ofyezogqp77u3gng}"
match: trim
hint: 登录 michael 后检查 sudo 授权、security 组与 Fail2ban action.d 目录权限；同时观察 sshd jail 在什么条件下触发 actionban。
```
