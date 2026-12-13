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
title: 监控平台的内部应用资料
kind: flag
prompt: |
  请提交 Health 内部应用数据中保存的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
~~~

~~~quiz
title: 监控主机的普通用户
kind: flag
prompt: |
  请提交 Health 主机上普通用户持有的完整 User Flag。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
~~~

~~~quiz
title: 监控主机的系统管理员
kind: flag
prompt: |
  请提交 Health 主机系统管理员持有的完整 Root Flag。
answer: "TTP{lzcdqyhcck2pynnu}"
match: trim
~~~
