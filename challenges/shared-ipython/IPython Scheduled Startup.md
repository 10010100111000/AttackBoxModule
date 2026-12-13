---
category: Linux Privilege Escalation
tags:
  - Cron
  - SSH
summary: 一项定期执行的脚本审阅任务，会在另一个账户的上下文中启动交互式工具。
level: medium
lab: shared
---

Shared 团队定期审核员工提交的工作资料。请核对结算服务和审核任务涉及的账户权限，分别提交两项 Flag。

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
