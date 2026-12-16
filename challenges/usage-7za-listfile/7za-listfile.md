---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 主机的日常维护任务需要处理备份文件。检查维护账户能够触发的操作，以及这些操作与系统管理权限之间的边界。
level: medium
lab: usage
---

目标主机提供了日常维护功能。请从公开业务入口开始，检查应用账户、主机访问和备份维护操作之间的信任边界。

**访问入口：** `http://<TARGET_IP>:80/`。公开 Web 服务开放在 TCP 80，后续主机访问使用 TCP 22。将目标 IP 添加到本机 hosts 文件：

```text
<TARGET_IP> usage.trytopwn.test
```

后续发现的管理入口和主机访问方式应通过实际枚举确认。

本题从靶机初始状态开始。无需先完成 Usage 综合题或 Admin Avatar Upload Challenge，也无需继承其他题目的 SSH 会话或靶机状态。请自行完成取得主机维护账户访问权限所需的前置利用。

**任务**

检查主机上的日常维护功能与权限配置，突破不合理的权限边界，并提交系统 Root Flag。

```quiz
title: Archive Maintenance
kind: flag
prompt: |
  提交系统 Root Flag。
hint: |
  取得主机账户访问后，检查其组成员关系、sudo 允许执行的完整命令和参数。尤其留意归档工具如何处理以特殊前缀开头的输入，以及通配符展开后的文件名。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
```
