---
category: Web Security
tags:
  - LFI
summary: Payroll 的业务记录与运营审计材料需要分别保护，请核对平台的数据访问边界。
level: medium
lab: trick
---

Payroll 分别保存薪资记录和运营审计材料。请核对审计资料的访问限制，提交材料中的 File Disclosure Flag。

```quiz
title: File Disclosure
kind: flag
prompt: |
  提交 Payroll 受限审计材料中的完整 File Disclosure Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: 比较不同服务访问业务数据和运营资料时的权限范围。
```
