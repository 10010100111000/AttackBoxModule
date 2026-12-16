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

**初始访问入口：** `http://<靶机 IP>:80/`。Nginx 默认虚拟主机直接提供公开站点，无需预先配置 hosts。DNS 区域名称为 `trick.test`，可直接向靶机 IP 查询 AXFR；发现 Payroll 虚拟主机后，再将实际发现的主机名映射到同一目标 IP。

运营团队还需要确认审计材料是否受到正确保护。

```quiz
title: File Disclosure
kind: flag
prompt: |
  提交 Payroll 受限审计材料中的完整 File Disclosure Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: Payroll 数据库账户具有独立的文件访问能力。观察登录接口能否反映数据库条件判断，并比较 MariaDB 服务账户对业务资料和系统文件的读取边界。
```
