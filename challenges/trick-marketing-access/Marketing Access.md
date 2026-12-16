---
summary: "从 Payroll 业务入口调查虚拟主机配置与 Marketing 文件加载功能，验证 Web 服务账户和主机账户之间的权限边界。"
level: medium
category: Web Security
tags:
  - DNS
  - Virtual Hosting
  - SQL Injection
  - MariaDB FILE
  - Path Traversal
  - Local File Inclusion
  - SSH
lab: trick
---

本题从靶机初始状态开始。请从目标 IP 的 DNS 与 HTTP 服务入手，发现 Payroll 虚拟主机，再通过 Payroll 的 SQL 注入与 MariaDB 文件读取能力发现 Marketing。只有在发现相应主机名后，才将其映射到目标 IP；AXFR 不会公开 Marketing 主机名。

**初始访问入口：** `http://<靶机 IP>:80/`。Nginx 默认虚拟主机直接提供公开站点。DNS 区域名称为 `trick.test`，可直接向目标 IP 查询 PTR 与 AXFR，无需预先配置 hosts。发现 Payroll 后再映射其主机名；Marketing 主机名则通过 Payroll 的文件读取路径发现。无需先完成其他 Trick Challenge。

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  从靶机初始状态开始，完成 Payroll 与 Marketing 之间的主机发现和文件访问路径，取得主机普通用户权限，并提交该用户持有的完整 Flag。
hint: |
  AXFR 只能帮助你发现 Payroll。继续检查 Payroll 登录请求的响应差异；数据库文件读取能力可以用于核对 Nginx 虚拟主机配置。发现 Marketing 主机名后，再检查其页面参数如何处理文件路径，以及 PHP-FPM 实际运行账户能够读取哪些文件。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
```
