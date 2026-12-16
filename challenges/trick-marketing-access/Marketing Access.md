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

本题从靶机初始状态开始。首先只将 `trick.test` 映射到平台提供的目标 IP，并通过 DNS 区域传送发现 `preprod-payroll.trick.test`。区域传送不会公开 Marketing 虚拟主机名。

进入 Payroll 站点后，检查登录请求及其数据库查询行为。利用该入口的 SQL 注入与 MariaDB 文件读取能力，检查 Nginx 虚拟主机配置，从中发现 Marketing 站点的实际主机名。确认名称后，再将其映射到同一目标 IP 并访问 Marketing 站点。

随后检查 Marketing 页面的文件加载参数，判断其路径处理是否能够越过预期目录边界。取得 PHP-FPM 进程可读取的主机文件后，继续验证服务账户与 SSH 主机账户之间的权限边界，并取得主机普通用户阶段的 Flag。

**初始访问入口：** `http://trick.test/`（HTTP TCP/80）。先只添加以下 hosts 映射：

```text
<TARGET_IP> trick.test
```

通过 AXFR 发现 Payroll 后，再添加实际发现的 Payroll 主机名；Marketing 主机名必须通过 Payroll 的 SQL 注入与文件读取路径发现，不能预先假定它会出现在 AXFR 结果中。确认 Marketing 主机名后，再将它映射到同一目标 IP。无需先完成其他 Trick Challenge。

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
