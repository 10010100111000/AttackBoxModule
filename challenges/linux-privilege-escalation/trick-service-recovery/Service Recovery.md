---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 一台企业主机将部分维护操作交给普通用户。请审查本地服务管理权限，确认它们是否遵守预期的权限边界。
level: hard
lab: trick
---

本题从已经取得的普通 SSH 用户会话开始。目标主机运行着多项系统维护服务，请检查本地文件权限与服务管理授权，完成本地权限提升。

本题是独立的 Linux 提权练习。你可以先完成同一靶机的 Web Challenge，取得 SSH 会话后再开始本题。

**访问方式：** SSH，TCP 22。

```quiz
title: 获取系统最高权限账户的 Flag
kind: flag
prompt: |
  在已取得普通 SSH 用户会话的基础上完成本地权限提升，并提交系统最高权限账户持有的完整 Flag。
answer: "TTP{ofyezogqp77u3gng}"
match: trim
```
