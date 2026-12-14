---
category: Linux Privilege Escalation
tags:
  - Sandbox Escape
  - SSH
summary: 一项仅供内部访问的 Redis 服务使用了受发行版打包方式影响的 Lua 运行环境。
level: medium
lab: shared
---

Shared 是一家提供商品浏览、购物车和测试结算功能的在线商店。请从靶机初始状态开始，自行侦察公开商店和结算业务，检查购物车数据处理方式，并通过真实应用路径取得普通 Linux 用户访问权限。继续审查定期任务与执行上下文，取得内部系统账户访问权限后，再调查仅绑定本地接口的 Redis 服务、内部程序的认证关系及 Lua 执行环境的安全边界。题面不预先提供域名、端口清单、SSH 服务信息、Redis 凭据或已有 Shell。

**访问入口：** https://shared.trytopwn.test/。将靶机 IP 映射到 shared.trytopwn.test；如果 HTTP 服务重定向到 HTTPS，使用响应指示的协议访问。

~~~quiz
title: 获取结算系统的 Flag
kind: flag
prompt: |
  检查商店的正常结算流程，提交从结算数据中取得的完整 Web Flag。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~

~~~quiz
title: 获取定期任务账户的 Flag
kind: flag
prompt: |
  审计定期任务及其执行上下文，提交该任务所使用账户持有的完整 User Flag。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~

~~~quiz
title: 获取 Redis 服务 Root Flag
kind: flag
prompt: |
  审计内部 Redis 服务的 Lua 执行边界，提交通过该服务权限边界取得的完整 Root Flag。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
