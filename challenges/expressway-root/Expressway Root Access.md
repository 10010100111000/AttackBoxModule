---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 一份遗留的授权策略看似限制了普通账户的权限，实际边界却需要重新审计。
level: easy
lab: expressway
---

从分配的靶机初始状态开始，自行侦察对外服务并识别远程接入入口。通过真实的认证流程取得普通 Linux 用户会话后，检查本地管理程序和授权规则，确认当前账户能够执行的操作，突破不应被授予的权限边界，并读取系统管理员的 Flag。题面不预先提供域名、端口清单、服务类型、凭据或已有 Shell。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交以系统管理员身份读取的完整 Root Flag。
answer: "TTP{bduc3ysepy6mnxdw}"
match: trim
~~~
