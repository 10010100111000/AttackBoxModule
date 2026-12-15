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

请从公开业务入口开始检查。你需要分别验证 Web 数据边界、主机账户之间的执行边界，以及内部服务的运行权限。

**访问入口：** https://shared.trytopwn.test/

请将靶机 IP 映射到 `shared.trytopwn.test`。靶机提供 HTTPS、HTTP 与 SSH 服务。

~~~quiz
title: 获取结算系统的 Flag
kind: flag
prompt: |
  检查商店的正常结算流程，提交从结算数据中取得的完整 Web Flag。
hint: |
  比较购物车数据在浏览器与结算服务之间的传递方式，留意服务端如何使用客户端提供的商品标识。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~

~~~quiz
title: 获取第二个系统账户的 Flag
kind: flag
prompt: |
  从初始系统账户继续检查定期任务与执行上下文，提交更高权限账户持有的完整 User Flag。
hint: |
  关注定时任务的执行用户、工作目录，以及启动程序时会加载的内容。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~

~~~quiz
title: 获取系统 Root Flag
kind: flag
prompt: |
  从已取得的系统账户继续审计内部服务的认证与运行权限，提交完整 Root Flag。
hint: |
  检查内部程序如何认证 Redis、Redis 的监听范围，以及服务进程实际使用的运行身份。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
