---
category: Linux Privilege Escalation
tags:
  - Sandbox Escape
  - SSH
summary: 一项仅供内部访问的 Redis 服务使用了受发行版打包方式影响的 Lua 运行环境。
level: medium
lab: shared
---

Shared Market 的公开商店依赖若干内部服务。请从商店入口开始，逐步检查业务数据、主机账户与内部服务之间的权限边界，再审查 Redis 的认证关系、服务版本、运行身份以及脚本执行环境。

**访问入口：** `https://shared.trytopwn.test/`

请先将靶机 IP 与 `shared.trytopwn.test` 建立 hosts 映射。

~~~quiz
title: 获取 Redis 服务 Root Flag
kind: flag
prompt: |
  从公开商店入口开始完成必要的主机访问路径，审计内部 Redis 服务的 Lua 执行边界，提交完整 Root Flag。
hint: |
  关注内部程序如何认证 Redis、Redis 绑定的网络接口，以及服务进程实际使用的运行身份。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
