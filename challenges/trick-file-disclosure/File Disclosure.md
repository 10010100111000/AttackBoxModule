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

**访问入口：** `http://trick.test/`。请从靶机初始状态开始，在 AttackBox 的 hosts 文件中将 `trick.test` 映射到平台提供的目标 IP；通过 DNS 和业务入口自行发现后续虚拟主机，并按需映射到同一目标 IP。

提交审计材料中的 File Disclosure Flag。

```quiz
title: File Disclosure
kind: flag
prompt: |
  提交 Payroll 受限审计材料中的完整 File Disclosure Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: Payroll 数据库账户具有独立的文件访问能力。观察登录接口能否反映数据库条件判断，并比较 MariaDB 服务账户对业务资料和系统文件的读取边界。
```
