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
  观察结算流程中商品选择数据的传递方式，以及服务端如何使用这些数据生成订单。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~

~~~quiz
title: dan_smith 用户 Flag
kind: flag
prompt: |
  提交 dan_smith 用户主目录中保存的完整 User Flag。
hint: |
  检查主机上的开发工具和定时任务如何加载启动配置，以及这些配置由哪个账户控制。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  从 dan_smith 账户继续审查内部 Redis 的认证与 Lua 执行边界，取得目标容器 root 并提交完整 Root Flag。
hint: |
  检查内部服务与本机数据存储之间的认证关系，以及该数据存储的脚本执行环境和运行身份。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
