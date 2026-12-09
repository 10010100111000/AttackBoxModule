---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
summary: 一条看似普通的协作账户配置，可能连接着应用数据库与主机身份。
level: medium
lab: delivery
---

你已取得 Delivery 主机上的普通用户访问权限。继续检查本地应用配置、身份数据与系统账户之间的关系，完成最后的权限边界验证。

**访问入口：** `http://delivery.trytopwn.test/`

在 AttackBox 的 hosts 文件中添加目标映射：

```text
TARGET_IP delivery.trytopwn.test helpdesk.delivery.trytopwn.test
```

SSH 服务位于 TCP 22。

~~~quiz
title: 获取 Delivery Web 阶段的 Flag
kind: flag
prompt: |
  提交 Delivery Web 业务阶段对应的完整 Flag。
answer: "TTP{m5h7g3k2v6q7d4ra}"
match: trim
~~~

~~~quiz
title: 获取普通用户的 Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{p3c7n5b2x4k6m7qd}"
match: trim
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交目标 Linux 管理员主目录中的完整 Flag。
answer: "TTP{r4t6w2j7c5n3q7ps}"
match: trim
~~~
