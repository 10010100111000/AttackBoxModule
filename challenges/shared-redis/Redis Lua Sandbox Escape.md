---
category: Linux Privilege Escalation
tags:
  - Sandbox Escape
  - SSH
summary: 一项仅供内部访问的 Redis 服务使用了受发行版打包方式影响的 Lua 运行环境。
level: medium
lab: shared
---

Shared 的结算、内部审核和数据存储服务分属不同岗位。请核对三项业务涉及的权限，分别提交结算系统、定期任务账户和数据服务的 Flag。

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
