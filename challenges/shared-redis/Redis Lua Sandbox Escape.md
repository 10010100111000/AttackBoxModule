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
  检查结算请求中的 `custom_cart` Cookie，以及商品编码如何参与服务端查询。
~~~

~~~quiz
title: dan_smith 用户 Flag
kind: flag
prompt: |
  提交 dan_smith 用户主目录中的完整 User Flag。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
hint: |
  检查定时任务启动 IPython 时使用的账户，以及该进程会读取哪些启动配置。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标主机 root 权限后，提交完整 Root Flag。
hint: |
  检查 `redis_connector_dev` 的连接配置与认证信息，再核对本机 Redis 的版本、监听范围和 Lua 脚本执行环境。
answer: "TTP{hnkroet2otiiupii}"
match: trim
~~~
