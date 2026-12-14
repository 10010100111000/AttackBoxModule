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

请从分配的靶机初始状态开始，自行侦察对外服务与业务入口，分别验证 Web 数据边界、主机账户之间的执行边界，以及内部服务的运行权限。

**初始入口：** http://<TARGET_IP>:80/。如果请求重定向到 HTTPS，请检查响应与 TLS 证书信息，并从实际页面或浏览器请求中识别所需主机名，再自行配置本地解析。不要预先假定结算服务或内部服务的主机名。

~~~quiz
title: 获取结算系统的 Flag
kind: flag
prompt: |
  检查商店的正常结算流程，提交从结算数据中取得的完整 Web Flag。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~

~~~quiz
title: 获取第二个系统账户的 Flag
kind: flag
prompt: |
  从初始系统账户继续检查定期任务与执行上下文，提交更高权限账户持有的完整 User Flag。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~

~~~quiz
title: 获取系统 Root Flag
kind: flag
prompt: |
  从已取得的系统账户继续审计内部服务的认证与运行权限，提交完整 Root Flag。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
