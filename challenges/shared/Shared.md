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

Shared 是一家提供日常用品的在线商店。访客可以浏览商品、维护购物车并提交测试订单。网站还依赖独立的结算服务和若干内部系统。

Shared Market 是一家在线商店，访客可以浏览商品并提交订单。最近，维护人员发现结算系统和主机上的一些内部服务之间存在不寻常的联系。

~~~quiz
title: 获取结算系统的 Flag
kind: flag
prompt: |
  检查商店的正常结算流程，提交从结算数据中取得的完整 Web Flag。
hint: |
  捕获正常结算请求，检查 custom_cart Cookie 如何保存商品编码与数量，再观察结算服务如何使用客户端提供的商品编码查询数据库。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~

~~~quiz
title: dan_smith 用户 Flag
kind: flag
prompt: |
  提交 dan_smith 用户主目录中保存的完整 User Flag。
hint: |
  从购物车结算请求入手，恢复主机登录凭据并通过 SSH 进入 james_mason。随后检查定期任务以哪个账户启动 IPython，以及它会加载哪些启动内容。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  从 dan_smith 账户继续审查内部 Redis 的认证与 Lua 执行边界，取得目标容器 root 并提交完整 Root Flag。
hint: |
  检查 redis_connector_dev 如何连接本机 Redis 并完成认证，再核对 Redis 的运行版本、身份和 Lua 脚本执行环境。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
