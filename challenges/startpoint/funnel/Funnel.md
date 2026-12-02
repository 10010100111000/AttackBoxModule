---
category: Linux Fundamentals
tags:
  - FTP
  - SSH
  - Port Forwarding
summary: 一份旧备份、一条仅供内部使用的数据库连接，让这座封闭系统留下一道裂缝。
level: easy
lab: funnel
---

Funnel 的运维团队同时维护文件传输、远程登录和数据库服务。公开网络上的服务看起来并不复杂，但一份遗留的业务资料可能改变你对整台主机的认识。

**访问方式：** 启动靶机后，使用攻击机连接目标的 FTP（TCP 21）与 SSH（TCP 22）服务。数据库不提供直接对外访问的端口。本题不包含 HTTP 网站。

```quiz
title: 获取 secrets 数据库 public.flag 表中的 Flag
kind: flag
prompt: |
  目标 Flag 保存在主机内部 PostgreSQL 的 secrets 数据库 public.flag 表中。请从提供的网络服务开始调查，取得该记录的完整 Flag 并提交。
answer: "TTP{4jqp6sz6nw6hi2kk}"
match: trim
```
