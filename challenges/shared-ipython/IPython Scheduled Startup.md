---
category: Linux Privilege Escalation
tags:
  - Cron
  - SSH
summary: 一项定期执行的脚本审阅任务，会在另一个账户的上下文中启动交互式工具。
level: medium
lab: shared
---

你已经通过 Shared 的 Web 阶段取得普通系统账户访问权限。主机上有一项定期运行的脚本审阅任务，负责处理团队提交的内容。

请检查任务的执行方式、工作目录和所调用程序的启动行为，确认普通账户是否能够影响另一个账户的执行上下文。

**前置条件：** 完成 Shared 的 Checkout Cookie Injection Challenge，并取得初始系统账户访问权限。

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
