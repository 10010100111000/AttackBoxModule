---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 检查一项遗留远程 Shell 服务，识别基于主机与用户名信任的无口令访问配置，并验证其实际权限范围。
tags:
  - RSH
  - Remote Access
  - Trust Relationship
---
# 备份主机信任关系

Northstar 的旧备份主机仍然开放 RSH。维护记录显示，备份服务账户 `support` 曾为了跨主机执行任务配置基于来源主机和用户名的信任规则，但这项配置一直没有重新审计。

请识别 RSH 服务，检查其认证机制与相关信任文件，以 `support` 作为远端账户，确认客户端是否能够在不提供账户密码的情况下执行命令，并读取该账户可访问的备份记录。

~~~quiz
title: RSH 备份标记
kind: flag
prompt: 提交你通过 RSH 远程命令读取到的完整标记值。
answer: "TTP{footprinting_rsh_6c91e4}"
hint: RSH 不使用 SSH 的密钥认证流程。检查远端账户的主机信任配置，并确认文件权限是否允许服务读取。
match: trim
~~~
