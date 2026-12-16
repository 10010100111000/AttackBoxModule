---
category: Linux Privilege Escalation
tags:
  - SQLi
  - Password Cracking
  - Credential Reuse
  - SSH
  - Cron
  - Sandbox Escape
summary: Shared Market 的内部服务并非都由同一套账户和权限规则管理。一次例行检查让你注意到其中一个服务的运行边界。
level: medium
lab: shared
---

Shared Market 的后台服务需要定期进行安全检查。你接手了一台相关主机，现有维护记录并不完整，服务之间的信任关系也有待确认。

~~~quiz
title: 结算系统 Flag
kind: flag
prompt: |
  提交结算流程中取得的完整 Web Flag。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
hint: |
  从正常购物车结算流程开始，检查客户端数据如何影响服务端查询。
~~~

~~~quiz
title: dan_smith 用户 Flag
kind: flag
prompt: |
  提交 dan_smith 用户主目录中的完整 User Flag。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
hint: |
  从结算业务中发现主机访问凭据，取得普通账户后，再检查后台定期任务如何运行。
~~~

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
