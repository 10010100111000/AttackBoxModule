---
summary: "Payroll 的业务记录与运营审计材料需要分别保护，请核对平台的数据访问边界。"
level: medium
category: Web Security
tags:
  - SQLi
  - DNS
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
  先从公开站点和 DNS 服务发现 Payroll 业务入口，再观察登录请求如何影响后台数据查询。
~~~

~~~quiz
title: File Disclosure
kind: flag
prompt: |
  提交从 Payroll 审计材料中读取的完整 Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: 继续观察登录接口的条件响应，比较数据库服务账户能够读取的业务资料与系统文件。
~~~
