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

Shared 通过在线商店处理日常订单，内部人员负责结算和维护。请分别提交结算系统、第二个系统账户和系统管理员的 Flag。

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
