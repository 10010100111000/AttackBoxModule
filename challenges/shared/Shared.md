---
category: Linux Privilege Escalation
tags:
  - SQLi
  - Password Cracking
  - Credential Reuse
  - Cron
  - Sandbox Escape
  - SSH
summary: 一家网店的结算系统与几项内部服务，共同构成了这台主机的信任边界。
level: medium
lab: shared
---

Shared Market 是一家提供日常用品的在线商店。访客可以浏览商品、维护购物车并提交订单；结算服务与主机上的内部系统之间存在值得调查的信任边界。

~~~quiz
title: 获取结算系统的 Flag
kind: flag
prompt: |
  检查商店的正常结算流程，提交从结算数据中取得的完整 Web Flag。
hint: |
  检查结算请求中的 `custom_cart` Cookie，观察商品编码如何参与服务端查询，以及查询结果如何进入订单页面。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~

~~~quiz
title: dan_smith 用户 Flag
kind: flag
prompt: |
  提交 dan_smith 用户主目录中保存的完整 User Flag。
hint: |
  检查定时任务启动 IPython 时使用的账户，以及 IPython 会读取哪些启动配置。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  检查内部数据服务与系统管理权限之间的边界，取得目标系统的 root 权限并提交完整 Root Flag。
hint: |
  检查 `redis_connector_dev` 的连接配置与认证信息，再核对本机 Redis 的版本、监听范围和 Lua 脚本执行环境。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
