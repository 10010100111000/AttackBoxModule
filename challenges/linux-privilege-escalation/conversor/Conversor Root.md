---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Python
summary: 审计普通用户可执行的特权程序，检查其进程扫描和解释器调用所继承的环境边界。
level: hard
lab: conversor
---

# Conversor Root

## 场景

你已经通过 SSH 获得普通 Linux 用户会话。主机允许该用户以 root 身份运行一个系统维护工具。

请检查该工具的版本、运行方式和它如何处理其他进程的环境信息。

## 任务

利用真实的本地权限边界缺陷取得 root 权限，并提交 Root Flag。

```quiz
title: Root Flag
kind: flag
prompt: |
  从普通 SSH 用户权限出发，利用主机上的特权维护工具取得 root，并提交 Root Flag。
answer: "TTP{e5e7214e87ce8ded}"
match: trim
hint: 除了检查 sudo 允许执行的命令，还要关注工具扫描其他进程时如何处理 Python 解释器及其环境变量。
```
