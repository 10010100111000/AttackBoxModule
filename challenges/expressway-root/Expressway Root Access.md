---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 一台主机上出现了两份管理工具，遗留的跨主机授权策略也并不像表面上那么安全。
level: easy
lab: expressway
---

你已经取得目标主机上的普通 Linux 用户会话。系统保留了多份本地管理工具和历史运维配置。请审计当前账户的权限边界，找到能够取得系统管理员权限的途径，并读取最终 Flag。

**访问入口：** `<TARGET_IP>`

目标名称为 `expressway.trytopwn.test`。如果攻击机无法解析该名称，请在本地 hosts 文件中将它映射到目标 IP。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交以系统管理员身份读取的完整 Root Flag。
answer: "TTP{bduc3ysepy6mnxdw}"
match: trim
~~~
