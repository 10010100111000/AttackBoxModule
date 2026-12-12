---
category: Linux Privilege Escalation
tags:
  - Cron
summary: Health 的后台任务由谁负责，系统维护权限是否受到限制？
level: medium
lab: health
---

Health 持续处理监控任务。值班人员查看监控结果，管理员维护服务器。请分别核对内部应用、普通用户和系统管理员的权限，提交对应的三枚 Flag。

~~~quiz
title: Retrieve the internal application's Flag
kind: flag
prompt: |
  提交从内部应用数据中取得的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
~~~

~~~quiz
title: Retrieve the Linux user's Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
~~~

~~~quiz
title: Retrieve the administrator's Flag
kind: flag
prompt: |
  提交管理员对应的完整 Flag。
answer: "TTP{lzcdqyhcck2pynnu}"
match: trim
~~~
