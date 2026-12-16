---
summary: "企业介绍站点背后还有日常运营业务，请确认其业务记录的访问边界。"
level: medium
category: Web Security
tags:
  - SQL Injection
  - Authentication Bypass
  - MariaDB
lab: trick
---

你获得了一台企业业务服务器的目标 IP。请从对外服务开始了解该企业的业务入口，并完成薪资业务记录的访问审查。

**访问入口：** `http://trick.test/`。在 AttackBox 的 hosts 文件中先将 `trick.test` 映射到平台提供的目标 IP；后续发现的本地业务主机名再映射到同一个目标 IP。

```quiz
title: 获取 Payroll 数据库 Flag
kind: flag
prompt: |
  提交 Payroll 数据库中的完整 Flag。
answer: "TTP{xorlezclchqfamyw}"
match: trim
hint: DNS 区域传送可能揭示独立的 Payroll 虚拟主机。检查登录请求中用户名如何参与后端查询，并比较不同输入条件下的响应。
```
