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
