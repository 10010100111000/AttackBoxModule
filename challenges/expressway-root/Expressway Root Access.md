---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 一份遗留的授权策略看似限制了普通账户的权限，实际边界却需要重新审计。
level: easy
lab: expressway
---

你已经取得目标主机上的普通 Linux 用户会话。请检查本地管理程序和授权规则，确认当前账户能够执行的操作，突破不应被授予的权限边界，并读取系统管理员的 Flag。

**目标：** 使用平台分配的靶机 IP。请自行检查本机授权与相关主机配置，不预先提供域名或服务清单。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交以系统管理员身份读取的完整 Root Flag。
answer: "TTP{bduc3ysepy6mnxdw}"
match: trim
~~~
