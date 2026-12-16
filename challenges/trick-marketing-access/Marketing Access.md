---
summary: "宣传网站承载公开业务内容，站点服务与主机账户之间是否保持了应有的隔离？"
level: medium
category: Web Security
tags:
  - DNS
  - Virtual Hosting
  - Local File Inclusion
  - Path Traversal
  - SSH
lab: trick
---

本题从靶机初始状态开始。先将 `trick.test` 映射到平台提供的目标 IP，并通过 DNS 区域传送发现 Payroll 虚拟主机。进入 Payroll 站点后，检查其数据库文件读取能力及 Nginx 配置，进一步定位 Marketing 虚拟主机；随后审查 Marketing 页面的文件加载行为，以及 PHP-FPM 服务账户与主机账户之间的权限边界。

**初始访问入口：** `http://trick.test/`。后续发现的本地业务主机名应在确认后再映射到同一目标 IP。无需先完成其他 Trick Challenge。

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
hint: Payroll 服务的配置资料可能揭示另一个虚拟主机。进入 Marketing 站点后，留意页面参数的处理方式，以及 PHP-FPM 实际运行账户能够读取哪些文件。
```
