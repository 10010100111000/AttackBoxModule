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
title: 网店结算记录
kind: flag
prompt: |
  请提交 Shared 商店结算数据中保存的完整 Web Flag。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~

~~~quiz
title: 定期审核任务的运行账户
kind: flag
prompt: |
  请提交负责运行定期审核任务的系统账户所持有的完整 User Flag。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~

~~~quiz
title: 网店服务器的系统管理员
kind: flag
prompt: |
  请提交 Shared 主机系统管理员持有的完整 Root Flag。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
