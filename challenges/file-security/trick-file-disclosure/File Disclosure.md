---
category: Web Security
tags:
  - SQLi
summary: 一次 Payroll 系统调查暴露了新的业务线索。请继续核对服务端数据访问权限，确认受保护的审计记录。
level: medium
lab: trick
---

你已经完成 Payroll Records 的入口发现与登录流程调查。Payroll 服务还依赖服务器端数据与配置；请继续评估这些数据的访问边界，找到独立保存的第二枚标记。

本题沿用前一阶段发现的 Payroll 主机名。若重新开始，请从 `trick.test` 重新枚举；只将实际发现的主机名映射到靶机 IP，不要预先添加未知域名。

**访问入口：** 使用前一阶段发现的 Payroll 站点。

```quiz
title: 获取 Payroll 服务关联文件中的 Flag
kind: flag
prompt: |
  提交 Payroll 服务关联的受保护文件中保存的完整 Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
```
