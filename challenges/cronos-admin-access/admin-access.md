---
summary: 测试真实 PHP/MySQL 后台的身份验证流程，获取授权页面内的目标数据。
level: medium
lab: cronos
---

# Admin Access

## 场景

Cronos 提供公开网站和 DNS 服务，运维人员另有一个内部管理站点。请从分配的靶机初始状态开始，自行侦察并识别公开 Web 入口，结合 DNS 服务发现实际存在的管理主机名，再检查该页面的 PHP/MySQL 身份验证流程。题面不预先提供隐藏管理站点的域名或内部入口。

**初始入口：** http://<靶机IP>:80/。从目标 IP 的公开 HTTP 响应开始；不要预先添加尚未发现的管理主机名。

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
