---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 一份遗留的授权策略看似限制了普通账户的权限，实际边界却需要重新审计。
level: easy
lab: expressway
---

请从全新靶机实例开始，不依赖其他 Challenge 的 Flag、会话或已取得的主机权限。先自行枚举远程接入服务，恢复普通 Linux 账户并通过 SSH 登录，再检查本地管理程序和授权规则，突破权限边界并取得 Root Flag。

**目标：** 使用平台分配的靶机 IP。从可达网络服务开始自行枚举，无需预先配置域名映射。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交以系统管理员身份读取的完整 Root Flag。
answer: "TTP{bduc3ysepy6mnxdw}"
match: trim
~~~
