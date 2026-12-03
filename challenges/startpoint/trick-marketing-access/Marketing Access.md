---
category: Web Security
tags:
  - LFI
summary: Marketing 团队的网站承载着企业的公开业务信息。请完成对该站点的安全评估，并取得目标主机的普通用户访问。
level: medium
lab: trick
---

Payroll 调查已经提供了另一项企业业务的线索。请定位 Marketing 网站，检查其正常页面与服务端行为，完成站点安全评估，并取得目标主机普通用户的访问权限。

访问前，请将前序调查中实际发现的 Marketing 主机名映射到靶机 IP。不要提前猜测或批量添加未知子域名。

**访问入口：** 使用前序枚举中发现的 Marketing 站点。

```quiz
title: 获取 Marketing 主机普通用户的 Flag
kind: flag
prompt: |
  取得目标主机普通用户的访问权限，并提交该用户持有的完整 Flag。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
```
