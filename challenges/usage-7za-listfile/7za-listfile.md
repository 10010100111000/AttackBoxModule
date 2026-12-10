---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 主机的日常维护任务需要处理备份文件。检查维护账户能够触发的操作，以及这些操作与系统管理权限之间的边界。
level: medium
lab: usage
---

目标主机提供了一个用于日常维护的账户。本题从该账户已经建立的 SSH 会话开始。

**前置条件**

请先完成同一 Usage 靶机的前置访问阶段，取得维护账户的 SSH 会话后再继续。本题不会预置该会话或提供额外凭据。

**访问准备**

SSH 服务开放在 TCP 22。将目标 IP 添加到本机 hosts 文件：

```text
<TARGET_IP> usage.trytopwn.test
```

**任务**

检查主机上的日常维护功能与权限配置，突破不合理的权限边界，并提交系统最高权限账户持有的完整 Flag。

```quiz
title: Archive Maintenance
kind: flag
prompt: |
  提交系统最高权限账户持有的完整 Flag。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
```
