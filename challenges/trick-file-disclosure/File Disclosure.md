---
summary: Payroll 的业务记录与运营审计材料需要分别保护，请核对平台的数据访问边界。
level: medium
lab: trick
---

# File Disclosure

Payroll 维护业务记录及相关审计材料。运营团队邀请你调查，公开业务入口是否会让访问者触及受限的运营资料。

**访问入口：** `http://<靶机IP>:80/`。从分配的目标初始状态开始调查公开业务；若发现需要域名访问的本地业务主机名，再自行将其映射到目标 IP。

提交审计材料中的 File Disclosure Flag。

```quiz
title: File Disclosure
kind: flag
prompt: |
  提交 Payroll 受限审计材料中的完整 File Disclosure Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: 比较不同服务访问业务数据和运营资料时的权限范围。
```
