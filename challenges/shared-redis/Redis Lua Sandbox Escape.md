---
category: Linux Privilege Escalation
tags:
  - Sandbox Escape
  - SSH
summary: 一项仅供内部访问的 Redis 服务使用了受发行版打包方式影响的 Lua 运行环境。
level: medium
lab: shared
---

你已经取得 Shared 主机上的内部系统账户访问权限。主机还运行着一个仅绑定本地接口的 Redis 服务，并由内部程序使用。

请检查内部程序与 Redis 之间的认证关系，确认服务版本、运行身份以及脚本执行环境的安全边界。

**前置条件：** 完成 Shared 的 IPython Scheduled Startup Challenge，并取得内部系统账户访问权限。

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
