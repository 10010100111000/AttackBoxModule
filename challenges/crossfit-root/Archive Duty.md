---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Cron
  - FTP
  - SSH
summary: 俱乐部的自动化维护任务持续处理会员消息，但它们的执行身份与文件权限是否匹配？
level: insane
lab: crossfit
---

你已经取得 IronPulse 的普通系统账户。接下来请审计自动化维护任务、文件传输服务与归档流程，确认这些组件之间的权限边界是否可靠。

完成前置的网站与普通账户阶段，最终取得系统管理员的 Flag。

**初始入口：** http://gym.trytopwn.test/

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交 IronPulse 网站服务账户持有的完整 Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
match: trim
~~~

~~~quiz
title: 普通系统账户
kind: flag
prompt: |
  提交普通系统账户持有的完整 User Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
match: trim
~~~

~~~quiz
title: 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Root Flag。
answer: "TTP{dpnvk674ehot4lra}"
match: trim
~~~
