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

**访问入口：** `http://<靶机 IP>:80/`。公开站点可直接通过目标 IP 访问。

运营团队还需要确认审计材料是否受到正确保护。

~~~quiz
title: Payroll 数据库 Flag
kind: flag
prompt: |
  提交 Payroll 业务数据库中取得的完整 Flag。
answer: "TTP{xorlezclchqfamyw}"
match: trim
hint: |
  从公开站点开始调查，确认登录请求如何影响后台数据查询。
~~~

```quiz
title: File Disclosure
kind: flag
prompt: |
  提交 Payroll 受限审计材料中的完整 File Disclosure Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: Payroll 数据库账户具有独立的文件访问能力。观察登录接口能否反映数据库条件判断，并比较 MariaDB 服务账户对业务资料和系统文件的读取边界。
```
