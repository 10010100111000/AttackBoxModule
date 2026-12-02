---
summary: 测试真实 PHP/MySQL 后台的身份验证流程，获取授权页面内的目标数据。
level: medium
lab: cronos
---

# Admin Access

## 场景

通过网络服务枚举发现了一个内部管理站点。该页面使用传统 PHP 后端及数据库账户认证。

## 任务

调查认证边界，访问后台的业务数据并提交 Web Authentication Flag。

~~~quiz
title: Web Authentication Flag
kind: flag
prompt: |
  通过真实登录逻辑获得管理后台业务信息中的 Flag。
answer: "TTP{nkgjrsn2mk2rq72z}"
match: trim
hint: 不同输入会如何影响登录查询的结果？
~~~
