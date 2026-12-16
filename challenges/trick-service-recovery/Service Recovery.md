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

本题从靶机初始状态开始。先从公开站点和 DNS 服务发现 Payroll 虚拟主机，再通过 Payroll 登录接口的 SQL 注入与 MariaDB 文件读取能力定位 Marketing 虚拟主机。检查 Marketing 文件加载行为并取得主机普通用户访问后，继续审查 Fail2ban 的服务维护权限与执行身份，完成系统权限审查。

**初始访问入口：** `http://trick.test/`。在 AttackBox 的 hosts 文件中先将 `trick.test` 映射到平台提供的目标 IP；后续发现的本地业务主机名再映射到同一目标 IP。无需先完成其他 Trick Challenge。

```quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{ofyezogqp77u3gng}"
match: trim
hint: 登录 michael 后检查 sudo 授权、security 组与 Fail2ban action.d 目录权限；同时观察 sshd jail 在什么条件下触发 actionban。
```
