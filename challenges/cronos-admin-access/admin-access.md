---
summary: 测试真实 PHP/MySQL 后台的身份验证流程，获取授权页面内的目标数据。
level: medium
lab: cronos
---

# Admin Access

## 场景

请从全新靶机实例开始，不依赖其他 Challenge 的域名、会话或 Flag。目标运行真实 DNS 服务和 HTTP 站点；通过网络信息发现内部管理站点。该页面使用传统 PHP 后端及数据库账户认证。

## 任务

**初始入口：** 目标 IP 的 TCP/UDP 53（DNS）和 TCP/80（HTTP）。从 DNS 记录发现管理站点后，调查认证边界，访问后台业务数据并提交 Web Authentication Flag。

~~~quiz
title: Web Authentication Flag
kind: flag
prompt: |
  通过真实登录逻辑获得管理后台业务信息中的 Flag。
answer: "TTP{nkgjrsn2mk2rq72z}"
match: trim
hint: 不同输入会如何影响登录查询的结果？
~~~
