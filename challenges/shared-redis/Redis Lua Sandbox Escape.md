---
category: Linux Privilege Escalation
tags:
  - Sandbox Escape
  - SSH
summary: 一项仅供内部访问的 Redis 服务使用了受发行版打包方式影响的 Lua 运行环境。
level: medium
lab: shared
---

Shared Market 的公开商店依赖若干内部服务。请从全新靶机实例开始，独立完成购物车数据审查、主机凭据恢复和普通账户访问，再检查内部 Redis 的认证关系、服务版本、运行身份以及脚本执行环境。

**初始访问入口：** `https://shared.trytopwn.test/`。先将 `shared.trytopwn.test` 映射到靶机 IP。购物车结算按钮会进入独立的 `checkout.shared.trytopwn.test`；请从正常结算流程发现该主机名后再映射，不要预先添加尚未发现的主机名。

本题不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。请从公开商店重新完成结算 SQL 注入、SSH 凭据恢复和 IPython 启动任务，取得 dan_smith 的账户访问后再审查 Redis；最终只提交 Root Flag。

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  审计内部 Redis 服务的 Lua 执行边界，取得目标容器 root 权限并提交完整 Root Flag。
hint: |
  以 dan_smith 身份检查 redis_connector_dev 的用途，观察它与本机 Redis 之间的认证过程。再核对 Redis 的运行版本、服务身份及 Lua 脚本执行环境。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
