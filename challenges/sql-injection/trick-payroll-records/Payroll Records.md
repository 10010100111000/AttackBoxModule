---
category: Web Security
tags:
  - SQLi
summary: 公司财务部门的工资系统只对内部员工开放。请从企业门户的公开入口寻找业务服务，并核实其数据访问边界。
level: medium
lab: trick
---

Trick 的公开门户只展示有限的企业介绍。你已获得靶机 IP，请先将初始站点映射到本机，再从公开页面和目标提供的网络服务开始调查，发现企业内部的 Payroll 管理系统。

请完成对 Payroll 登录业务的安全评估，并提交系统数据库中保存的完整 Flag。

**访问准备**

只添加初始域名，不要预先猜测或批量添加其他主机名：

```sh
echo '<TARGET_IP> trick.test' | sudo tee -a /etc/hosts
```

访问入口：`http://trick.test/`。

```quiz
title: 获取 Payroll 数据库中的 Flag
kind: flag
prompt: |
  提交 Payroll 管理系统数据库中保存的完整 Flag。
answer: "TTP{xorlezclchqfamyw}"
match: trim
```
