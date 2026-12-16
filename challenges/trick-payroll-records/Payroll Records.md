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

**初始访问入口：** `http://<靶机 IP>:80/`。Nginx 默认虚拟主机直接提供公开站点，无需预先配置 hosts。DNS 区域名称为 `trick.test`，可直接向靶机 IP 发起 PTR 与 AXFR 查询；发现 Payroll 虚拟主机后，再按需将实际发现的主机名映射到同一靶机 IP。

```quiz
title: 获取 Payroll 数据库 Flag
kind: flag
prompt: |
  提交 Payroll 数据库中的完整 Flag。
answer: "TTP{xorlezclchqfamyw}"
match: trim
hint: DNS 区域传送可能揭示独立的 Payroll 虚拟主机。检查登录请求中用户名如何参与后端查询，并比较不同输入条件下的响应。
```
