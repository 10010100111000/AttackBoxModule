---
summary: Payroll 的业务记录与运营审计材料需要分别保护，请核对平台的数据访问边界。
level: medium
category: Web Security
tags:
  - SQL Injection
  - MariaDB FILE
  - File Disclosure
lab: trick
---

# File Disclosure

Payroll 维护业务记录及相关审计材料。运营团队邀请你调查，公开业务入口是否会让访问者触及受限的运营资料。

**访问入口：** `http://trick.test/`（HTTP TCP/80）。请从靶机初始状态开始，在 AttackBox 的 hosts 文件中只将 `trick.test` 映射到平台提供的目标 IP。通过 DNS 区域传送发现 Payroll 虚拟主机后，再将实际发现的主机名映射到同一目标 IP。

本题目标止于 Payroll 阶段：检查其登录功能和数据库账户的文件读取能力，取得受限审计材料中的 File Disclosure Flag。无需发现或访问 Marketing 虚拟主机。

```quiz
title: File Disclosure
kind: flag
prompt: |
  提交 Payroll 受限审计材料中的完整 File Disclosure Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: Payroll 数据库账户具有独立的文件访问能力。观察登录接口能否反映数据库条件判断，并比较 MariaDB 服务账户对业务资料和系统文件的读取边界。
```
